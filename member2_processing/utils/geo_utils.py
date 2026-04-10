"""
Geospatial Utilities
--------------------
Helpers for CRS transforms, bounds, and geometry operations.
"""

import rasterio
from rasterio.warp import transform_bounds, reproject, Resampling
from shapely.geometry import box
from typing import Tuple


def get_bbox_wgs84(tif_path: str) -> Tuple[float, float, float, float]:
    """Return the bounding box of a GeoTIFF in WGS84 coordinates."""
    with rasterio.open(tif_path) as src:
        bounds = src.bounds
        return transform_bounds(src.crs, "EPSG:4326", *bounds)


def reproject_tif(src_path: str, dst_path: str, dst_crs: str = "EPSG:3857"):
    """Reproject a GeoTIFF to a target CRS."""
    with rasterio.open(src_path) as src:
        transform, width, height = rasterio.warp.calculate_default_transform(
            src.crs, dst_crs, src.width, src.height, *src.bounds
        )
        kwargs = src.meta.copy()
        kwargs.update({"crs": dst_crs, "transform": transform,
                       "width": width, "height": height})

        with rasterio.open(dst_path, "w", **kwargs) as dst:
            for i in range(1, src.count + 1):
                reproject(
                    source=rasterio.band(src, i),
                    destination=rasterio.band(dst, i),
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=transform,
                    dst_crs=dst_crs,
                    resampling=Resampling.bilinear,
                )


def bbox_to_polygon(bbox: Tuple[float, float, float, float]):
    """Convert a (minx, miny, maxx, maxy) tuple to a Shapely polygon."""
    return box(*bbox)
