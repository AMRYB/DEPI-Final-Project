# Microsoft Azure Implementation

This folder maps the EuroSAT data engineering project to the Microsoft cloud stack used in a typical Microsoft Data Engineering track.

## Microsoft Services Used

| Layer | Microsoft Service | Project Role |
| --- | --- | --- |
| Storage | Azure Data Lake Storage Gen2 | Stores Bronze, Silver, and Gold pipeline outputs |
| Orchestration | Azure Data Factory | Runs ingestion, validation, split, ML, and Gold publishing steps |
| Compute | Azure Databricks or Azure ML | Runs Python pipeline and EfficientNetV2 training notebook |
| Warehouse | Azure Synapse Analytics | Exposes Gold tables for SQL analytics |
| BI | Power BI | Presents dataset quality, class distribution, and model KPIs |
| Governance | Azure Key Vault | Stores secrets and service credentials |
| Monitoring | Azure Monitor | Tracks pipeline success, failures, and data quality alerts |

## Included Artifacts

```text
microsoft_azure/
  architecture/microsoft_cloud_architecture.md
  adf/pipelines/pl_eurosat_medallion_pipeline.json
  adf/linked_services/
  adf/datasets/
  synapse/ddl/create_eurosat_gold_schema.sql
  synapse/stored_procedures/sp_load_eurosat_gold.sql
  powerbi/eurosat_dashboard_spec.md
  deployment/main.bicep
```

## Cloud Flow

```text
Kaggle/Uploaded EuroSAT data
        |
        v
ADLS Gen2 raw/eurosat
        |
        v
ADF pipeline
        |
        +--> Databricks/Azure ML runs src/eurosat_pipeline.py
        |
        v
ADLS Gen2 bronze/silver/gold
        |
        v
Synapse external tables/views
        |
        v
Power BI dashboard
```

## Validation

Run from the project root:

```powershell
python scripts\validate_microsoft_cloud.py
```

This checks the Azure artifacts, JSON validity, Synapse SQL files, Power BI dashboard spec, and Bicep deployment template.
