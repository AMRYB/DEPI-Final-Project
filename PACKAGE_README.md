# DEPI Final Project Github Package

This package contains the EuroSAT data engineering project.

Raw data and model binaries are excluded for GitHub size limits.

Download model artifacts from the Local package or Kaggle output.

Main components:

- Bronze, Silver, and Gold data engineering pipeline
- Microsoft Azure cloud implementation
- Azure Data Factory artifacts
- Azure Synapse SQL artifacts
- Power BI dashboard specification
- ML notebook and evaluation reports

Validation:

```powershell
python scripts\validate_project.py
python scripts\validate_microsoft_cloud.py
python scripts\validate_model_artifacts.py
python -m pytest tests -q
```
