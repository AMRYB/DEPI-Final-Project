# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Preprocessing
# MAGIC Tiles large GeoTIFF images into 512x512 patches and normalizes pixel values.

# COMMAND ----------

import os
import numpy as np
import rasterio
from rasterio.windows import Window

# COMMAND ----------

# Parameters (passed via ADF)
dbutils.widgets.text("input_path", "/mnt/bronze/images/")
dbutils.widgets.text("output_path", "/mnt/silver/preprocessed/")
dbutils.widgets.text("tile_size", "512")

INPUT_PATH = dbutils.widgets.get("input_path")
OUTPUT_PATH = dbutils.widgets.get("output_path")
TILE_SIZE = int(dbutils.widgets.get("tile_size"))

# COMMAND ----------

def tile_image(src_path: str, output_dir: str, tile_size: int = 512):
    """Split a large GeoTIFF into smaller tiles."""
    with rasterio.open(src_path) as src:
        for i in range(0, src.width, tile_size):
            for j in range(0, src.height, tile_size):
                window = Window(i, j, tile_size, tile_size)
                transform = src.window_transform(window)
                data = src.read(window=window)

                # Skip empty tiles
                if data.sum() == 0:
                    continue

                profile = src.profile.copy()
                profile.update({
                    "height": tile_size,
                    "width": tile_size,
                    "transform": transform
                })

                tile_name = f"{os.path.basename(src_path).replace('.tif','')}_{i}_{j}.tif"
                out_path = os.path.join(output_dir, tile_name)
                with rasterio.open(out_path, "w", **profile) as dst:
                    dst.write(data)

# COMMAND ----------

def normalize(arr: np.ndarray) -> np.ndarray:
    """Normalize array to [0, 1]."""
    arr = arr.astype(np.float32)
    return (arr - arr.min()) / (arr.max() - arr.min() + 1e-8)

# COMMAND ----------

# Process all input tiles
input_files = [f for f in os.listdir(INPUT_PATH) if f.endswith(".tif")]
for f in input_files:
    tile_image(os.path.join(INPUT_PATH, f), OUTPUT_PATH, TILE_SIZE)

print(f"✅ Processed {len(input_files)} source images")
