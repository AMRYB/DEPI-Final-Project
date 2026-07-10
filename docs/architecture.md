# ️ Architecture Documentation

## Medallion Architecture Overview

This project follows the **Medallion Architecture** pattern, organizing data into three quality layers:

###  Bronze Layer (Raw)
- **Owner:** Member 1
- **Content:** Raw satellite images as ingested from APIs
- **Format:** GeoTIFF (`.tif`)
- **Path:** `data/bronze/images/{region}/{year}/{month}/{tile_id}.tif`
- **Retention:** Indefinite (immutable)

###  Silver Layer (Processed)
- **Owner:** Member 2
- **Content:** Cleaned images + ML model outputs (road masks + vectors)
- **Format:** GeoTIFF masks + GeoJSON vectors
- **Path:** `data/silver/road_masks/...` and `data/silver/road_vectors/...`
- **Retention:** 6 months rolling

###  Gold Layer (Business-Ready)
- **Owner:** Member 3
- **Content:** Updated map layer with change detection applied
- **Format:** Synapse tables + final GeoJSON
- **Path:** `data/gold/updated_maps/`
- **Retention:** Versioned, indefinite

---

## Component Diagram

```
┌─────────────────┐
│ Satellite APIs  │
│ (Sentinel/Maxar)│
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────────┐
│ Azure Data      │────▶│ ADLS Gen2        │
│ Factory         │     │ Bronze Layer     │
└─────────────────┘     └────────┬─────────┘
                                 │
                                 ▼
                        ┌──────────────────┐
                        │ Azure Databricks │
                        │ Preprocessing    │
                        └────────┬─────────┘
                                 │
                                 ▼
                        ┌──────────────────┐
                        │ Azure ML         │
                        │ U-Net Inference  │
                        └────────┬─────────┘
                                 │
                                 ▼
                        ┌──────────────────┐
                        │ ADLS Gen2        │
                        │ Silver Layer     │
                        └────────┬─────────┘
                                 │
                                 ▼
                        ┌──────────────────┐
                        │ Azure Synapse    │
                        │ Change Detection │
                        └────────┬─────────┘
                                 │
                                 ▼
                        ┌──────────────────┐
                        │ ADLS Gen2 +      │
                        │ Gold Layer       │
                        └────────┬─────────┘
                                 │
                                 ▼
                        ┌──────────────────┐
                        │ Power BI         │
                        │ Dashboard        │
                        └──────────────────┘
```

---

## Data Flow

1. **Ingestion (Bronze):** ADF triggers daily/weekly to fetch new satellite tiles from APIs
2. **Processing (Silver):** Databricks preprocesses tiles (cloud masking, normalization, tiling) and runs U-Net inference to produce road segmentation masks; vectors are then extracted
3. **Modeling (Gold):** Synapse compares new road vectors with the existing OSM/internal map and classifies changes (New/Modified/Removed)
4. **Visualization:** Power BI consumes Gold tables to display KPIs and maps

---

## Security & Governance

- **Authentication:** Managed Identity for all Azure-to-Azure communication
- **Secrets:** Azure Key Vault for all credentials
- **Access Control:** RBAC at the storage account level
- **Data Governance:** Azure Purview catalogs all datasets
- **Encryption:** At rest (storage) and in transit (TLS 1.2+)
