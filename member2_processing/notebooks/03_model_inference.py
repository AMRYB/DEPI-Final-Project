import os
import numpy as np
import rasterio
import torch
import mlflow.pytorch
dbutils.widgets.text('input_path', '/mnt/silver/cloud_masked/')
dbutils.widgets.text('output_path', '/mnt/silver/road_masks/')
dbutils.widgets.text('model_name', 'road_unet')
dbutils.widgets.text('model_version', 'latest')
INPUT = dbutils.widgets.get('input_path')
OUTPUT = dbutils.widgets.get('output_path')
MODEL_NAME = dbutils.widgets.get('model_name')
MODEL_VERSION = dbutils.widgets.get('model_version')
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = mlflow.pytorch.load_model(f'models:/{MODEL_NAME}/{MODEL_VERSION}')
model.to(device).eval()
print(f' Model {MODEL_NAME} v{MODEL_VERSION} loaded on {device}')

def predict_tile(tif_path: str, output_path: str, threshold: float=0.5):
    with rasterio.open(tif_path) as src:
        data = src.read()[:3]
        profile = src.profile
    img = data.astype(np.float32) / 255.0
    tensor = torch.from_numpy(img).unsqueeze(0).to(device)
    with torch.no_grad():
        logits = model(tensor)
        probs = torch.sigmoid(logits).cpu().numpy()[0, 0]
    mask = (probs > threshold).astype(np.uint8)
    profile.update({'count': 1, 'dtype': 'uint8', 'nodata': 0})
    with rasterio.open(output_path, 'w', **profile) as dst:
        dst.write(mask, 1)
    return float(probs.mean())
files = [f for f in os.listdir(INPUT) if f.endswith('.tif')]
results = []
for f in files:
    confidence = predict_tile(os.path.join(INPUT, f), os.path.join(OUTPUT, f.replace('.tif', '_mask.tif')))
    results.append({'tile': f, 'avg_confidence': confidence})
print(f' Inference complete on {len(files)} tiles')
display(spark.createDataFrame(results))
