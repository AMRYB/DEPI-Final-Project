# Databricks notebook source
# MAGIC %md
# MAGIC # 04 - Raster to Vector
# MAGIC Converts binary road masks into vector LineStrings (GeoJSON).

# COMMAND ----------

import os
import json
import rasterio
from rasterio.features import shapes
from shapely.geometry import shape, mapping
import geopandas as gpd

# COMMAND ----------

dbutils.widgets.text("input_path", "/mnt/silver/road_masks/")
dbutils.widgets.text("output_path", "/mnt/silver/road_vectors/")
dbutils.widgets.text("min_length_m", "50")

INPUT = dbutils.widgets.get("input_path")
OUTPUT = dbutils.widgets.get("output_path")
MIN_LENGTH = float(dbutils.widgets.get("min_length_m"))

# COMMAND ----------

def mask_to_vectors(mask_path: str, output_geojson: str, min_length_m: float = 50):
    """Vectorize a binary mask into LineStrings."""
    with rasterio.open(mask_path) as src:
        mask = src.read(1)
        transform = src.transform
        crs = src.crs

    # Polygonize
    polygons = []
    for geom, value in shapes(mask, mask=(mask == 1), transform=transform):
        if value == 1:
            polygons.append(shape(geom))

    if not polygons:
        print(f"⚠️ No roads detected in {mask_path}")
        return

    # Convert polygons to centerlines (skeletonize) - simplified approach
    gdf = gpd.GeoDataFrame(geometry=polygons, crs=crs)
    gdf["geometry"] = gdf.geometry.boundary  # Approximate as polygon boundaries
    gdf = gdf.to_crs("EPSG:3857")            # Metric CRS for length filtering
    gdf["length_m"] = gdf.geometry.length
    gdf = gdf[gdf["length_m"] >= min_length_m]
    gdf = gdf.to_crs("EPSG:4326")            # Output in WGS84

    gdf["road_class"] = gdf["length_m"].apply(_classify_road)
    gdf.to_file(output_geojson, driver="GeoJSON")
    print(f"✅ Saved {len(gdf)} road segments → {output_geojson}")


def _classify_road(length_m: float) -> str:
    """Heuristic road classification by length."""
    if length_m > 5000:
        return "highway"
    elif length_m > 1000:
        return "primary"
    elif length_m > 200:
        return "secondary"
    return "residential"

# COMMAND ----------

files = [f for f in os.listdir(INPUT) if f.endswith("_mask.tif")]
for f in files:
    mask_to_vectors(
        os.path.join(INPUT, f),
        os.path.join(OUTPUT, f.replace("_mask.tif", "_roads.geojson")),
        MIN_LENGTH,
    )

print(f"✅ Vectorization complete on {len(files)} masks")
