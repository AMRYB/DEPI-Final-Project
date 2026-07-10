from __future__ import annotations
import argparse
import json
from pathlib import Path

def load_label_map(path: Path) -> dict[int, str]:
    raw = json.loads(path.read_text(encoding='utf-8'))
    if all((str(key).isdigit() for key in raw)):
        return {int(index): label for index, label in raw.items()}
    return {int(index): label for label, index in raw.items()}

def top_k_predictions(probabilities, idx_to_label: dict[int, str], top_k: int):
    ranked = sorted(enumerate((float(probability) for probability in probabilities)), key=lambda item: item[1], reverse=True)
    return [{'class_name': idx_to_label[int(index)], 'probability': probability} for index, probability in ranked[:top_k]]

def load_image(path: Path, image_size: int):
    import tensorflow as tf
    image_bytes = tf.io.read_file(str(path))
    image = tf.image.decode_image(image_bytes, channels=3, expand_animations=False)
    image.set_shape([None, None, 3])
    image = tf.image.resize(image, [image_size, image_size], antialias=True)
    image = tf.cast(image, tf.float32)
    return tf.expand_dims(image, axis=0)

def predict(model_path: Path, labels_path: Path, image_path: Path, image_size: int, top_k: int):
    from tensorflow import keras
    model = keras.models.load_model(model_path)
    idx_to_label = load_label_map(labels_path)
    image = load_image(image_path, image_size)
    probabilities = model.predict(image, verbose=0)[0]
    return top_k_predictions(probabilities, idx_to_label, top_k)

def main() -> None:
    parser = argparse.ArgumentParser(description='Predict a EuroSAT image class.')
    parser.add_argument('--model', required=True, type=Path, help='Path to .keras model.')
    parser.add_argument('--labels', required=True, type=Path, help='Path to eurosat_label_map.json.')
    parser.add_argument('--image', required=True, type=Path, help='Path to an RGB image.')
    parser.add_argument('--image-size', default=224, type=int, help='Model image size.')
    parser.add_argument('--top-k', default=3, type=int, help='Number of predictions to print.')
    args = parser.parse_args()
    predictions = predict(args.model, args.labels, args.image, args.image_size, args.top_k)
    print(json.dumps(predictions, indent=2))
if __name__ == '__main__':
    main()
