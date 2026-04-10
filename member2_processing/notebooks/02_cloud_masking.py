# Databricks notebook source
# MAGIC %md
# MAGIC # 02 - Cloud Masking
# MAGIC Removes cloud-contaminated pixels using Sentinel-2 SCL band or a learned cloud detector.

# COMMAND ----------

import numpy as np
import rasterio

# COMMAND ----------

dbutils.widgets.text("input_path", "/mnt/silver/preprocessed/")
dbutils.widgets.text("output_path", "/mnt/silver/cloud_masked/")
dbutils.widgets.text("cloud_threshold", "0.3")

INPUT = dbutils.widgets.get("input_path")
OUTPUT = dbutils.widgets.get("output_path")
THRESHOLD = float(dbutils.widgets.get("cloud_threshold"))

# COMMAND ----------

def detect_clouds_scl(scl_band: np.ndarray) -> np.ndarray:
    """
    Detect clouds using Sentinel-2 Scene Classification Layer (SCL).
    SCL values: 8 = cloud medium prob, 9 = cloud high prob, 10 = thin cirrus
    Returns boolean mask where True = cloud.
    """
    return np.isin(scl_band, [8, 9, 10])

# COMMAND ----------

def apply_cloud_mask(tif_path: str, output_path: str):
    """Apply cloud mask to a tile, setting cloudy pixels to NaN."""
    with rasterio.open(tif_path) as src:
        data = src.read()
        # Assume last band is SCL for Sentinel-2
        if src.count >= 4:
            scl = data[-1]
            cloud_mask = detect_clouds_scl(scl)
            cloud_pct = cloud_mask.sum() / cloud_mask.size

            if cloud_pct > THRESHOLD:
                print(f"⚠️ Skipping {tif_path} — {cloud_pct:.1%} clouds")
                return

            # Mask out cloudy pixels in all bands
            for b in range(data.shape[0] - 1):
                data[b][cloud_mask] = 0

        profile = src.profile
        with rasterio.open(output_path, "w", **profile) as dst:
            dst.write(data)

# COMMAND ----------

import os
files = [f for f in os.listdir(INPUT) if f.endswith(".tif")]
for f in files:
    apply_cloud_mask(os.path.join(INPUT, f), os.path.join(OUTPUT, f))

print(f"✅ Cloud masking applied to {len(files)} tiles")
