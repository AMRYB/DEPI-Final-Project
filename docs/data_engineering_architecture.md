# EuroSAT Data Engineering Architecture

## Goal

The project is a data engineering pipeline for satellite imagery. It prepares EuroSAT images through a medallion architecture and publishes analytics tables that support model training, evaluation, and reporting.

The machine learning notebook is one stage in the pipeline, not the whole project.

## Architecture

```text
Kaggle EuroSAT Dataset
        |
        v
Bronze: image_manifest.csv
        |
        v
Silver: data_quality_report.json + dataset_split.csv
        |
        v
ML Stage: EfficientNetV2 training notebook
        |
        v
Gold: dataset_summary.json + class_distribution.csv
      model_performance_by_class.csv + project_kpis.json
```

## Bronze Layer

The Bronze layer stores the raw inventory of image files. It does not transform image content. It records:

- image ID
- source system
- class name
- file name and extension
- file size
- source path
- ingestion timestamp

Output:

```text
bronze/image_manifest.csv
```

## Silver Layer

The Silver layer applies quality checks and produces a deterministic dataset split.

Quality rules:

- source image files must exist
- image files must be non-empty
- image IDs must be unique
- class distribution must be measurable
- production runs should contain all 10 EuroSAT classes

Outputs:

```text
silver/data_quality_report.json
silver/dataset_split.csv
```

## Gold Layer

The Gold layer contains analytics-ready outputs for dashboards and presentation.

Outputs:

```text
gold/dataset_summary.json
gold/class_distribution.csv
gold/model_performance_by_class.csv
gold/project_kpis.json
```

## Orchestration

The logical pipeline definition is stored in:

```text
pipelines/eurosat_medallion_pipeline.json
```

The runnable local/Kaggle implementation is:

```text
src/eurosat_pipeline.py
```

Example Kaggle run:

```bash
python src/eurosat_pipeline.py \
  --input-root /kaggle/input/eurosat-dataset \
  --output-dir /kaggle/working/eurosat_pipeline \
  --metrics reports/eurosat_metrics.json
```

## Data Engineering Value

This project demonstrates:

- dataset discovery
- ingestion metadata
- medallion architecture
- data quality gates
- deterministic stratified splitting
- analytics marts
- model metrics integration into Gold reporting
- reproducible pipeline validation
