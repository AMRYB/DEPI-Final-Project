"""
Metadata Extractor
------------------
Extracts geospatial and acquisition metadata from raw GeoTIFF tiles
and writes records to the bronze.image_catalog table.
"""

import os
import json
from datetime import datetime
import rasterio
from rasterio.warp import transform_bounds


def extract_metadata(tif_path: str, provider: str, region: str) -> dict:
    """Extract metadata from a GeoTIFF file."""
    with rasterio.open(tif_path) as src:
        bounds = src.bounds
        bbox_wgs84 = transform_bounds(src.crs, "EPSG:4326", *bounds)

        metadata = {
            "tile_id": os.path.basename(tif_path).replace(".tif", ""),
            "region": region,
            "provider": provider,
            "acquisition_date": _extract_date_from_filename(tif_path),
            "resolution_m": src.res[0],
            "width": src.width,
            "height": src.height,
            "bands": src.count,
            "crs": str(src.crs),
            "bbox_wgs84": list(bbox_wgs84),
            "file_path": tif_path,
            "file_size_mb": round(os.path.getsize(tif_path) / (1024 * 1024), 2),
            "ingested_at": datetime.utcnow().isoformat(),
        }
    return metadata


def _extract_date_from_filename(path: str) -> str:
    """Try to extract acquisition date from the filename pattern."""
    name = os.path.basename(path)
    for token in name.split("_"):
        try:
            return datetime.strptime(token[:8], "%Y%m%d").date().isoformat()
        except ValueError:
            continue
    return None


def validate_tile(tif_path: str) -> bool:
    """Run integrity checks on a tile."""
    try:
        with rasterio.open(tif_path) as src:
            if src.count == 0 or src.width == 0 or src.height == 0:
                return False
            if src.crs is None:
                return False
        return True
    except Exception:
        return False


def batch_process(input_dir: str, provider: str, region: str, output_json: str):
    """Process all tiles in a directory and write metadata to JSON."""
    metadata_list = []
    for fname in os.listdir(input_dir):
        if not fname.endswith(".tif"):
            continue
        path = os.path.join(input_dir, fname)
        if not validate_tile(path):
            print(f"⚠️ Invalid tile skipped: {fname}")
            continue
        metadata_list.append(extract_metadata(path, provider, region))

    with open(output_json, "w") as f:
        json.dump(metadata_list, f, indent=2)

    print(f"✅ Processed {len(metadata_list)} tiles")
    return metadata_list


if __name__ == "__main__":
    batch_process(
        input_dir="/mnt/bronze/images/egypt-cairo/2026/04",
        provider="sentinel",
        region="egypt-cairo",
        output_json="/tmp/metadata.json",
    )
