# DEPI Final Project Ready Folder

This folder is the final local delivery package.

## What Is Included

- Full EuroSAT data engineering project code
- Bronze/Silver/Gold medallion pipeline
- Pipeline outputs generated from the local EuroSAT dataset
- Executed Kaggle model notebook
- Downloaded model artifacts
- Final reports and validation evidence
- Static HTML dashboard
- Microsoft Azure cloud implementation artifacts
- Raw EuroSAT RGB dataset used by the pipeline
- Tests and validation scripts

## Dataset Used For Final Run

```text
data/raw/eurosat_rgb/EuroSAT
```

The submitted folder is self-contained for the RGB EuroSAT pipeline. It includes the 27,000 RGB images used by the project.

## Final Pipeline Outputs

```text
pipeline_outputs/full_eurosat_run/bronze/image_manifest.csv
pipeline_outputs/full_eurosat_run/silver/data_quality_report.json
pipeline_outputs/full_eurosat_run/silver/dataset_split.csv
pipeline_outputs/full_eurosat_run/gold/dataset_summary.json
pipeline_outputs/full_eurosat_run/gold/class_distribution.csv
pipeline_outputs/full_eurosat_run/gold/model_performance_by_class.csv
pipeline_outputs/full_eurosat_run/gold/project_kpis.json
```

## Dashboard

Open this file in a browser:

```text
reports/eurosat_data_engineering_dashboard.html
```

## Microsoft Cloud Part

The Microsoft/Azure implementation is under:

```text
microsoft_azure/
```

It includes:

- Azure Data Lake Storage Gen2 architecture
- Azure Data Factory orchestration JSON
- Azure Databricks/Azure ML compute stage design
- Azure Synapse Gold schema and load procedure
- Power BI dashboard specification
- Azure Bicep deployment template

Run the Microsoft artifact validation:

```powershell
python scripts\validate_microsoft_cloud.py
```

## Final Run Results

| Item | Value |
| --- | ---: |
| Data quality passed | True |
| Images processed | 27,000 |
| Classes | 10 |
| Train split | 18,900 |
| Validation split | 4,050 |
| Test split | 4,050 |
| TTA test accuracy | 96.72% |

## Validation Commands

Run from this folder:

```powershell
python scripts\validate_project.py
python scripts\validate_model_artifacts.py
python scripts\validate_microsoft_cloud.py
python scripts\validate_submission_package.py
python -m pytest tests -q
```

Validated result:

```text
Project validation passed.
Model artifact validation passed.
Microsoft Azure validation passed.
Submission package validation passed.
18 passed, 6 skipped.
```

The local environment does not have TensorFlow installed, so model loading is skipped locally. The `.keras` file and label map are structurally valid, and full model loading should be done on Kaggle or any TensorFlow environment.
