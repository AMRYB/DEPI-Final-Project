#  Member 1 — Data Ingestion Engineer

##  Responsibility
Ingest raw satellite imagery from external providers and land it in the **Bronze Layer** of ADLS Gen2.

---

##  Deliverables
-  Azure Data Factory pipelines for each provider (Sentinel, Maxar, Planet)
-  Bronze layer organized by `region/year/month/tile_id`
-  Metadata catalog for all ingested tiles
-  Schema validation and file integrity checks

---

##  Folder Structure

```
member1_ingestion/
├── adf_pipelines/         # ADF pipeline JSON definitions
├── linked_services/       # ADF linked services
├── datasets/              # ADF dataset definitions
└── scripts/               # Python helper scripts
```

---

##  Tasks

1. **Setup ADF Linked Services**
   - ADLS Gen2 connection
   - REST API connections to satellite providers
2. **Build Ingestion Pipelines**
   - Sentinel-2 via Sentinel Hub API
   - Maxar via SecureWatch API
   - Planet via Planet API
3. **Metadata Capture**
   - Extract acquisition date, bbox, cloud cover
   - Write to a metadata table
4. **Quality Checks**
   - File integrity (CRC validation)
   - Schema validation
   - Cloud cover threshold filtering

---

##  Handoff to Member 2

**Output Location:** `data/bronze/images/{region}/{year}/{month}/{tile_id}.tif`

**Output Format:** GeoTIFF with embedded geospatial metadata

**Notification:** Triggers downstream pipeline via ADF event trigger

---

##  Testing
```bash
pytest tests/test_ingestion.py
```
