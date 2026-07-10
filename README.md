# DEPI Final Project - EuroSAT Data Engineering Pipeline

This repository contains a satellite-image data engineering project built around the Kaggle EuroSAT dataset. The core deliverable is a reproducible medallion pipeline that ingests image metadata, validates data quality, creates a stratified ML split, and publishes Gold analytics tables for reporting and model evaluation.

The EfficientNetV2 notebook is the ML stage inside the pipeline, not the whole project.

Dataset: [apollo2506/eurosat-dataset](https://www.kaggle.com/datasets/apollo2506/eurosat-dataset)

The final submission folder includes the raw RGB dataset used by the project:

```text
data/raw/eurosat_rgb/EuroSAT
```

## Microsoft Cloud Stack

The project includes a Microsoft Azure implementation plan and deployable-style artifacts:

- Azure Data Lake Storage Gen2 for Raw/Bronze/Silver/Gold storage
- Azure Data Factory for orchestration
- Azure Databricks or Azure ML for Python pipeline and model training
- Azure Synapse Analytics for Gold SQL serving tables
- Power BI for dashboarding
- Azure Key Vault for secrets
- Azure Monitor for pipeline monitoring

Artifacts are stored under:

```text
microsoft_azure/
```

## Data Engineering Scope

The project demonstrates:

- Dataset discovery from a Kaggle-mounted source
- Bronze ingestion manifest
- Silver data quality checks
- Deterministic stratified train/validation/test split
- Gold analytics marts
- Model metrics integration into reporting tables
- Lightweight pipeline validation without heavy ML dependencies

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
ML Stage: EfficientNetV2 Kaggle notebook
        |
        v
Gold: dataset_summary.json
      class_distribution.csv
      model_performance_by_class.csv
      project_kpis.json
```

Runnable pipeline:

```bash
python src/eurosat_pipeline.py \
  --input-root /kaggle/input/eurosat-dataset \
  --output-dir /kaggle/working/eurosat_pipeline \
  --metrics reports/eurosat_metrics.json
```

Logical orchestration definition:

```text
pipelines/eurosat_medallion_pipeline.json
```

## Current ML Results

| Metric | Value |
| --- | ---: |
| Images | 27,000 |
| Classes | 10 |
| Train / Validation / Test | 18,900 / 4,050 / 4,050 |
| Model | EfficientNetV2B0 |
| Best validation accuracy | 97.11% |
| Test accuracy | 96.17% |
| Test top-3 accuracy | 99.88% |
| TTA test accuracy | 96.72% |

The executed training notebook is:

```text
notebooks/eurosat_efficientnetv2_kaggle.ipynb
```

## Repository Structure

```text
config/
  eurosat_pipeline_config.json          # Dataset, quality, and split config

pipelines/
  eurosat_medallion_pipeline.json       # Logical orchestration plan

src/
  eurosat_pipeline.py                   # Bronze/Silver/Gold pipeline
  eurosat_predict.py                    # Local inference utility

notebooks/
  eurosat_efficientnetv2_kaggle.ipynb   # Executed Kaggle ML stage

reports/
  eurosat_metrics.json                  # Parsed model metrics
  classification_report.csv             # Per-class metrics
  data_engineering_validation.md        # Final validation evidence
  final_report.md                       # Final write-up

docs/
  data_engineering_architecture.md      # DE architecture
  eurosat_data_dictionary.md            # Bronze/Silver/Gold schemas
  kaggle_run_guide.md                   # Kaggle reproduction steps

models/
  README.md                             # Where to place Kaggle model artifacts

data/raw/
  eurosat_rgb/EuroSAT                   # Included RGB EuroSAT dataset

microsoft_azure/
  README.md                             # Microsoft Azure implementation guide
  adf/                                  # Azure Data Factory pipeline artifacts
  synapse/                              # Synapse SQL schema and procedure
  powerbi/                              # Power BI dashboard specification
  deployment/                           # Bicep template
```

The older Azure road-extraction folders are retained as an optional cloud blueprint, but the finished and validated project in this branch is the EuroSAT data engineering pipeline with an ML evaluation stage.

## How to Run on Kaggle

1. Create or open a Kaggle notebook.
2. Add the dataset: `apollo2506/eurosat-dataset`.
3. Run the medallion pipeline:

```bash
python src/eurosat_pipeline.py \
  --input-root /kaggle/input/eurosat-dataset \
  --output-dir /kaggle/working/eurosat_pipeline \
  --metrics reports/eurosat_metrics.json
```

4. Run `notebooks/eurosat_efficientnetv2_kaggle.ipynb` with GPU enabled.
5. Download the generated model artifacts from `/kaggle/working`.

## Local Validation

Run the lightweight project validation:

```bash
python scripts/validate_project.py
```

Run the tests:

```bash
pytest tests
```

Validate the Microsoft cloud artifacts:

```bash
python scripts/validate_microsoft_cloud.py
```

Validate that the submission folder contains its own data, model, outputs, and dashboard:

```bash
python scripts/validate_submission_package.py
```

The validation script checks the notebook, reports, configs, pipeline definition, docs, Python syntax, and a sample medallion pipeline run.

Build the static dashboard after running the pipeline:

```bash
python scripts/build_static_dashboard.py \
  --pipeline-output /kaggle/working/eurosat_pipeline \
  --output /kaggle/working/eurosat_dashboard.html
```

## Local Inference

After downloading the saved `.keras` model and `eurosat_label_map.json` from Kaggle:

```bash
python scripts/validate_model_artifacts.py
```

```bash
python src/eurosat_predict.py \
  --model models/eurosat_efficientnetv2b0_final.keras \
  --labels models/eurosat_label_map.json \
  --image path/to/test_image.jpg
```

To run the demo app:

```bash
streamlit run app/streamlit_app.py
```

## Project Status

Completed:

- Bronze ingestion manifest
- Silver quality report
- Silver train/validation/test split
- Gold dataset and model KPI outputs
- Kaggle ML training notebook
- Final model metrics report
- Data dictionary and architecture docs
- Reusable inference script
- Streamlit demo scaffold
- Microsoft Azure architecture, ADF, Synapse, Power BI, and Bicep artifacts
- Automated project validation and tests
