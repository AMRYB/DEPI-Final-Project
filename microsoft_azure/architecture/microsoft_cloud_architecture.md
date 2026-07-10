# Microsoft Cloud Architecture

## Objective

Deploy the EuroSAT data engineering pipeline on Microsoft Azure using services from the Microsoft data platform.

## Target Architecture

```text
EuroSAT Dataset
   |
   v
Azure Data Lake Storage Gen2
   raw/eurosat/
   bronze/eurosat/
   silver/eurosat/
   gold/eurosat/
   |
   v
Azure Data Factory
   pl_eurosat_medallion_pipeline
   |
   +--> Azure Databricks / Azure ML
   |      src/eurosat_pipeline.py
   |      notebooks/eurosat_efficientnetv2_kaggle.ipynb
   |
   v
Azure Synapse Analytics
   gold.DimEuroSATClass
   gold.FactEuroSATSplit
   gold.FactModelPerformance
   gold.FactProjectKpi
   |
   v
Power BI
   Data quality dashboard
   Class distribution dashboard
   Model performance dashboard
```

## Azure Data Lake Layout

```text
raw/eurosat/rgb/
bronze/eurosat/image_manifest/
silver/eurosat/data_quality/
silver/eurosat/dataset_split/
gold/eurosat/dataset_summary/
gold/eurosat/class_distribution/
gold/eurosat/model_performance/
gold/eurosat/project_kpis/
models/eurosat/
```

## ADF Pipeline Stages

1. Validate source path in ADLS.
2. Run the medallion Python pipeline.
3. Check data quality report.
4. Load Gold outputs into Synapse.
5. Refresh Power BI dataset.
6. Send monitoring event.

## Synapse Serving Layer

Synapse exposes Gold outputs as SQL tables:

- `gold.DimEuroSATClass`
- `gold.FactEuroSATSplit`
- `gold.FactModelPerformance`
- `gold.FactProjectKpi`

Power BI consumes these tables for reporting.

## Monitoring

Pipeline monitoring focuses on:

- ADF run status
- row count processed
- data quality pass/fail
- expected class count
- model KPI availability
- Power BI refresh status
