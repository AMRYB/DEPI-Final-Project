"""
Classify Changes
----------------
Refines change classification beyond binary NEW / MATCHED / REMOVED:
adds MODIFIED detection based on geometry similarity thresholds.
"""

import geopandas as gpd
from shapely.geometry import LineString


def classify_changes(extracted: gpd.GeoDataFrame,
                     existing: gpd.GeoDataFrame,
                     length_tolerance: float = 0.05,
                     buffer_m: float = 10.0) -> gpd.GeoDataFrame:
    """
    Classify each extracted road as NEW / MODIFIED / UNCHANGED.

    Args:
        extracted: GeoDataFrame of newly extracted roads (WGS84)
        existing:  GeoDataFrame of current dim_roads (WGS84)
        length_tolerance: Relative length difference threshold (5% default)
        buffer_m: Spatial buffer for matching
    """
    extracted = extracted.to_crs("EPSG:3857").copy()
    existing = existing.to_crs("EPSG:3857").copy()
    extracted["length_m"] = extracted.geometry.length
    existing["length_m"] = existing.geometry.length

    existing_buffer = existing.copy()
    existing_buffer["geometry"] = existing_buffer.geometry.buffer(buffer_m)

    joined = gpd.sjoin(
        extracted, existing_buffer[["geometry", "road_sk", "length_m"]],
        predicate="intersects", how="left", lsuffix="new", rsuffix="exist",
    )

    def _label(row):
        if pd.isna(row.get("road_sk")):
            return "NEW"
        diff = abs(row["length_m_new"] - row["length_m_exist"])
        rel_diff = diff / max(row["length_m_exist"], 1e-6)
        return "MODIFIED" if rel_diff > length_tolerance else "UNCHANGED"

    import pandas as pd
    joined["change_type"] = joined.apply(_label, axis=1)
    return joined.to_crs("EPSG:4326")


def summarize(classified: gpd.GeoDataFrame) -> dict:
    """Produce a summary count of each change type."""
    counts = classified["change_type"].value_counts().to_dict()
    return {
        "NEW":       counts.get("NEW", 0),
        "MODIFIED":  counts.get("MODIFIED", 0),
        "UNCHANGED": counts.get("UNCHANGED", 0),
        "total":     len(classified),
    }
