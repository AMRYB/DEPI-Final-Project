from __future__ import annotations
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp'}

def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)

def count_images(path: Path) -> int:
    return sum((1 for file_path in path.rglob('*') if file_path.suffix.lower() in IMAGE_EXTENSIONS))

def main() -> None:
    raw_data_options = [ROOT / 'data' / 'raw' / 'eurosat_dataset' / 'EuroSAT', ROOT / 'data' / 'raw' / 'eurosat_rgb' / 'EuroSAT']
    raw_data = next((path for path in raw_data_options if path.exists()), None)
    model = ROOT / 'models' / 'eurosat_efficientnetv2b0_final.keras'
    weights = ROOT / 'models' / 'eurosat_efficientnetv2b0_best.weights.h5'
    labels = ROOT / 'models' / 'eurosat_label_map.json'
    if raw_data is None and (not model.exists()) and (not weights.exists()) and (not labels.exists()):
        print('OK: GitHub package excludes raw data and model binaries')
        print('Submission package validation passed.')
        return
    quality = ROOT / 'pipeline_outputs' / 'full_eurosat_run' / 'silver' / 'data_quality_report.json'
    summary = ROOT / 'pipeline_outputs' / 'full_eurosat_run' / 'gold' / 'dataset_summary.json'
    dashboard = ROOT / 'reports' / 'eurosat_data_engineering_dashboard.html'
    required = [raw_data, model, weights, labels, quality, summary, dashboard]
    missing = [str(path) for path in required if not path.exists()]
    assert_true(not missing, f'Missing submission assets: {missing}')
    image_count = count_images(raw_data)
    assert_true(image_count == 27000, f'Expected 27,000 included images, found {image_count}')
    quality_payload = json.loads(quality.read_text(encoding='utf-8'))
    summary_payload = json.loads(summary.read_text(encoding='utf-8'))
    assert_true(quality_payload['passed'] is True, 'Data quality report did not pass')
    assert_true(summary_payload['row_count'] == 27000, 'Gold summary row count mismatch')
    assert_true(summary_payload['class_count'] == 10, 'Gold summary class count mismatch')
    manifest_sample = (ROOT / 'pipeline_outputs' / 'full_eurosat_run' / 'bronze' / 'image_manifest.csv').read_text(encoding='utf-8')[:2000]
    expected_internal_paths = ['data\\raw\\eurosat_dataset\\EuroSAT', 'data\\raw\\eurosat_rgb\\EuroSAT']
    assert_true(any((path in manifest_sample for path in expected_internal_paths)), 'Manifest does not point to internal raw data')
    print('OK: raw EuroSAT RGB data is included')
    print('OK: model artifacts are included')
    print('OK: pipeline outputs were generated from internal data')
    print('OK: dashboard is included')
    print('Submission package validation passed.')
if __name__ == '__main__':
    main()
