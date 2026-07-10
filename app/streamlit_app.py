from __future__ import annotations
from pathlib import Path
import numpy as np
import streamlit as st
import tensorflow as tf
from PIL import Image
from tensorflow import keras
from src.eurosat_predict import load_label_map, top_k_predictions
DEFAULT_MODEL_PATH = Path('models/eurosat_efficientnetv2b0_final.keras')
DEFAULT_LABELS_PATH = Path('models/eurosat_label_map.json')
IMAGE_SIZE = 224

@st.cache_resource
def load_model(model_path: str):
    return keras.models.load_model(model_path)

@st.cache_data
def load_labels(labels_path: str) -> dict[int, str]:
    return load_label_map(Path(labels_path))

def prepare_image(image: Image.Image) -> tf.Tensor:
    image = image.convert('RGB').resize((IMAGE_SIZE, IMAGE_SIZE))
    array = np.asarray(image).astype('float32')
    return tf.expand_dims(array, axis=0)
st.set_page_config(page_title='EuroSAT Classifier', page_icon=':satellite:')
st.title('EuroSAT Land-Use Classifier')
model_path = st.text_input('Model path', str(DEFAULT_MODEL_PATH))
labels_path = st.text_input('Label map path', str(DEFAULT_LABELS_PATH))
uploaded = st.file_uploader('Upload an RGB satellite image', type=['jpg', 'jpeg', 'png'])
if uploaded:
    image = Image.open(uploaded)
    st.image(image, caption='Input image', width=320)
    if Path(model_path).exists() and Path(labels_path).exists():
        model = load_model(model_path)
        labels = load_labels(labels_path)
        probs = model.predict(prepare_image(image), verbose=0)[0]
        st.subheader('Top predictions')
        for prediction in top_k_predictions(probs, labels, top_k=3):
            st.write(f"{prediction['class_name']}: {prediction['probability']:.2%}")
    else:
        st.warning('Download the Kaggle model artifacts and place them under models/.')
