"""
OSM Comparison
--------------
Compares newly extracted road vectors with existing OpenStreetMap data
to identify candidate changes before they are written to Synapse.
"""

import geopandas as gpd
from shapely.geometry import LineString
import requests


def fetch_osm_roads(bbox: tuple) -> gpd.GeoDataFrame:
    """Fetch road network from OSM Overpass API for a given bbox."""
    minx, miny, maxx, maxy = bbox
    query = f"""
    [out:json][timeout:60];
    (
      way["highway"]({miny},{minx},{maxy},{maxx});
    );
    out geom;
    """
    resp = requests.post(
        "https://overpass-api.de/api/interpreter",
        data={"data": query},
        timeout=120,
    )
    resp.raise_for_status()
    elements = resp.json().get("elements", [])

    rows = []
    for el in elements:
        if "geometry" not in el:
            continue
        coords = [(p["lon"], p["lat"]) for p in el["geometry"]]
        if len(coords) >= 2:
            rows.append({
                "osm_id": el["id"],
                "highway": el.get("tags", {}).get("highway", "unknown"),
                "geometry": LineString(coords),
            })
    return gpd.GeoDataFrame(rows, crs="EPSG:4326")


def compare_with_osm(extracted_geojson: str, bbox: tuple,
                     buffer_m: float = 10.0) -> dict:
    """Compare extracted roads with OSM and return a change summary."""
    extracted = gpd.read_file(extracted_geojson).to_crs("EPSG:3857")
    osm = fetch_osm_roads(bbox).to_crs("EPSG:3857")

    osm_buffer = osm.copy()
    osm_buffer["geometry"] = osm_buffer.geometry.buffer(buffer_m)

    # Spatial join: extracted roads within OSM buffer = matched
    matched = gpd.sjoin(extracted, osm_buffer, predicate="within", how="left")
    new_roads = matched[matched["index_right"].isna()]
    matched_roads = matched[matched["index_right"].notna()]

    # Removed roads: in OSM but no extracted road within buffer
    extracted_buffer = extracted.copy()
    extracted_buffer["geometry"] = extracted_buffer.geometry.buffer(buffer_m)
    osm_in_extracted = gpd.sjoin(osm, extracted_buffer, predicate="within", how="left")
    removed_roads = osm_in_extracted[osm_in_extracted["index_right"].isna()]

    return {
        "new_count":     len(new_roads),
        "matched_count": len(matched_roads),
        "removed_count": len(removed_roads),
        "new":     new_roads.to_crs("EPSG:4326"),
        "matched": matched_roads.to_crs("EPSG:4326"),
        "removed": removed_roads.to_crs("EPSG:4326"),
    }


if __name__ == "__main__":
    result = compare_with_osm(
        extracted_geojson="/mnt/silver/road_vectors/cairo_roads.geojson",
        bbox=(31.1, 30.0, 31.3, 30.1),
    )
    print(f"NEW: {result['new_count']} | "
          f"MATCHED: {result['matched_count']} | "
          f"REMOVED: {result['removed_count']}")
