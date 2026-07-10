#  Data Dictionary

## Bronze Layer

### `bronze.images`
Raw satellite imagery as ingested.

| Field | Type | Description |
|-------|------|-------------|
| tile_id | STRING | Unique tile identifier |
| region | STRING | Geographic region |
| acquisition_date | TIMESTAMP | Date image was captured |
| provider | STRING | Sentinel / Maxar / Planet |
| resolution_m | FLOAT | Pixel resolution in meters |
| cloud_cover_pct | FLOAT | Cloud coverage percentage |
| bbox | GEOGRAPHY | Bounding box of the tile |
| file_path | STRING | ADLS path to the .tif file |
| file_size_mb | FLOAT | File size |
| ingested_at | TIMESTAMP | Ingestion timestamp |

---

## Silver Layer

### `silver.road_masks`
Binary segmentation masks from the U-Net model.

| Field | Type | Description |
|-------|------|-------------|
| mask_id | STRING | Unique mask identifier |
| tile_id | STRING | FK to bronze.images |
| model_version | STRING | Version of model used |
| confidence_avg | FLOAT | Average pixel confidence |
| processed_at | TIMESTAMP | Processing timestamp |
| file_path | STRING | ADLS path to mask .tif |

### `silver.road_vectors`
Vectorized road geometries.

| Field | Type | Description |
|-------|------|-------------|
| vector_id | STRING | Unique vector identifier |
| tile_id | STRING | FK to bronze.images |
| geometry | GEOGRAPHY | LINESTRING geometry |
| road_class | STRING | Highway / Primary / Secondary |
| length_m | FLOAT | Road length in meters |
| extracted_at | TIMESTAMP | Extraction timestamp |

---

## Gold Layer

### `gold.dim_roads`
Dimension table for all roads.

| Field | Type | Description |
|-------|------|-------------|
| road_sk | BIGINT | Surrogate key |
| osm_id | STRING | OpenStreetMap ID (if exists) |
| geometry | GEOGRAPHY | Final road geometry |
| road_class | STRING | Road classification |
| status | STRING | Active / Removed |
| valid_from | DATE | Start of validity |
| valid_to | DATE | End of validity (NULL if current) |

### `gold.dim_regions`
| Field | Type | Description |
|-------|------|-------------|
| region_sk | INT | Surrogate key |
| region_name | STRING | Region name |
| country | STRING | Country |
| boundary | GEOGRAPHY | Polygon boundary |

### `gold.dim_time`
| Field | Type | Description |
|-------|------|-------------|
| date_sk | INT | YYYYMMDD format |
| date | DATE | Calendar date |
| year | INT | Year |
| month | INT | Month |
| quarter | INT | Quarter |

### `gold.fact_road_changes`
| Field | Type | Description |
|-------|------|-------------|
| change_id | BIGINT | Unique change ID |
| road_sk | BIGINT | FK to dim_roads |
| region_sk | INT | FK to dim_regions |
| date_sk | INT | FK to dim_time |
| change_type | STRING | NEW / MODIFIED / REMOVED |
| length_change_m | FLOAT | Length difference |
| confidence | FLOAT | Detection confidence |
| detected_at | TIMESTAMP | Detection timestamp |
