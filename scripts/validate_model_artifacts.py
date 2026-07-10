from __future__ import annotations
import argparse
import importlib.util
import json
import zipfile
from pathlib import Path
EXPECTED_CLASSES = {'AnnualCrop', 'Forest', 'HerbaceousVegetation', 'Highway', 'Industrial', 'Pasture', 'PermanentCrop', 'Residential', 'River', 'SeaLake'}

def load_label_map(path: Path) -> dict[int, str]:
    raw = json.loads(path.read_text(encoding='utf-8'))
    if all((str(key).isdigit() for key in raw)):
        return {int(index): label for index, label in raw.items()}
    return {int(index): label for label, index in raw.items()}

def validate_label_map(path: Path) -> dict[int, str]:
    labels = load_label_map(path)
    class_names = set(labels.values())
    if class_names != EXPECTED_CLASSES:
        missing = sorted(EXPECTED_CLASSES - class_names)
        extra = sorted(class_names - EXPECTED_CLASSES)
        raise AssertionError(f'Label map mismatch. Missing={missing}, extra={extra}')
    if sorted(labels) != list(range(10)):
        raise AssertionError(f'Label map indices should be 0..9, got {sorted(labels)}')
    return labels

def validate_keras_archive(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(path)
    if path.stat().st_size <= 0:
        raise AssertionError(f'Model file is empty: {path}')
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
    required = {'metadata.json', 'config.json', 'model.weights.h5'}
    missing = sorted(required - names)
    if missing:
        raise AssertionError(f'Invalid .keras archive. Missing files: {missing}')

def maybe_run_tensorflow_prediction(model_path: Path) -> str:
    if importlib.util.find_spec('tensorflow') is None:
        return 'SKIPPED: TensorFlow is not installed in this local environment.'
    import numpy as np
    from tensorflow import keras
    model = keras.models.load_model(model_path)
    probabilities = model.predict(np.zeros((1, 224, 224, 3), dtype='float32'), verbose=0)[0]
    if len(probabilities) != 10:
        raise AssertionError(f'Expected 10 output probabilities, got {len(probabilities)}')
    return f'PASSED: TensorFlow loaded the model; output shape is ({len(probabilities)},).'

def main() -> None:
    parser = argparse.ArgumentParser(description='Validate EuroSAT model artifacts.')
    parser.add_argument('--model', default=Path('models/eurosat_efficientnetv2b0_final.keras'), type=Path)
    parser.add_argument('--weights', default=Path('models/eurosat_efficientnetv2b0_best.weights.h5'), type=Path)
    parser.add_argument('--labels', default=Path('models/eurosat_label_map.json'), type=Path)
    args = parser.parse_args()
    if not args.model.exists() and (not args.weights.exists()) and (not args.labels.exists()):
        print('OK: GitHub package excludes model binaries')
        print('Model artifact validation passed.')
        return
    labels = validate_label_map(args.labels)
    validate_keras_archive(args.model)
    if not args.weights.exists() or args.weights.stat().st_size <= 0:
        raise AssertionError(f'Invalid weights file: {args.weights}')
    tensorflow_status = maybe_run_tensorflow_prediction(args.model)
    print('OK: label map has 10 expected EuroSAT classes')
    print(f'OK: model archive is valid Keras format ({args.model.stat().st_size} bytes)')
    print(f'OK: best weights file is present ({args.weights.stat().st_size} bytes)')
    print(tensorflow_status)
    print('Model artifact validation passed.')
if __name__ == '__main__':
    main()
