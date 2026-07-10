# Final Report: EuroSAT Data Engineering Pipeline

## Objective

Build a data engineering pipeline for satellite image analytics using the EuroSAT Kaggle dataset. The pipeline prepares image metadata through Bronze, Silver, and Gold layers, then connects the curated dataset to an ML classification stage.

The project is designed to show data engineering work first: ingestion, validation, splitting, analytics marts, and reproducible validation. The EfficientNetV2 model is used as a downstream ML consumer of the engineered dataset.

## Dataset

- Source: `apollo2506/eurosat-dataset`
- Image type: RGB satellite image patches
- Total images in the recorded ML run: 27,000
- Number of classes: 10
- Split:
  - Train: 18,900
  - Validation: 4,050
  - Test: 4,050

## Pipeline Design

| Layer | Output | Purpose |
| --- | --- | --- |
| Bronze | `image_manifest.csv` | Raw image inventory with ingestion metadata |
| Silver | `data_quality_report.json` | Quality gates for existence, empty files, duplicates, and classes |
| Silver | `dataset_split.csv` | Deterministic stratified train/validation/test split |
| Gold | `dataset_summary.json` | Dataset-level serving summary |
| Gold | `class_distribution.csv` | Analytics-ready class distribution by split |
| Gold | `model_performance_by_class.csv` | Per-class model metrics |
| Gold | `project_kpis.json` | Final dashboard KPIs |

Runnable implementation:

```text
src/eurosat_pipeline.py
```

Logical orchestration:

```text
pipelines/eurosat_medallion_pipeline.json
```

## Data Quality Rules

- Dataset must contain image records.
- Every source image path must exist.
- Image files must be non-empty.
- Generated image IDs must be unique.
- Class distribution must be measurable.
- Full production runs should contain all 10 EuroSAT classes.

## ML Stage

The model uses EfficientNetV2B0 with ImageNet transfer learning. Training is split into two phases:

1. Train the classification head while the pretrained backbone is frozen.
2. Fine-tune the later backbone layers with a low learning rate.

The final evaluation uses test-time augmentation to average predictions across augmented versions of each image.

## Results

| Metric | Value |
| --- | ---: |
| Best validation accuracy | 97.11% |
| Final validation accuracy | 97.11% |
| Test accuracy | 96.17% |
| Test top-3 accuracy | 99.88% |
| TTA test accuracy | 96.72% |
| Test loss | 0.3963 |

## Per-Class Performance

| Class | Precision | Recall | F1-score | Support |
| --- | ---: | ---: | ---: | ---: |
| AnnualCrop | 0.9724 | 0.9378 | 0.9548 | 450 |
| Forest | 0.9570 | 0.9889 | 0.9727 | 450 |
| HerbaceousVegetation | 0.9387 | 0.9533 | 0.9460 | 450 |
| Highway | 0.9548 | 0.9573 | 0.9561 | 375 |
| Industrial | 0.9893 | 0.9867 | 0.9880 | 375 |
| Pasture | 0.9559 | 0.9400 | 0.9479 | 300 |
| PermanentCrop | 0.9569 | 0.9467 | 0.9517 | 375 |
| Residential | 0.9867 | 0.9889 | 0.9878 | 450 |
| River | 0.9604 | 0.9707 | 0.9655 | 375 |
| SeaLake | 0.9955 | 0.9911 | 0.9933 | 450 |

## Deliverables

- Data engineering pipeline: `src/eurosat_pipeline.py`
- Pipeline definition: `pipelines/eurosat_medallion_pipeline.json`
- Pipeline config: `config/eurosat_pipeline_config.json`
- Architecture doc: `docs/data_engineering_architecture.md`
- Data dictionary: `docs/eurosat_data_dictionary.md`
- Executed Kaggle notebook: `notebooks/eurosat_efficientnetv2_kaggle.ipynb`
- Metrics JSON: `reports/eurosat_metrics.json`
- Classification report: `reports/classification_report.csv`
- Inference script: `src/eurosat_predict.py`
- Streamlit demo scaffold: `app/streamlit_app.py`
- Validation script: `scripts/validate_project.py`

## Conclusion

The project now has a clear data engineering story: EuroSAT data is discovered, inventoried, validated, split, and published into analytics-ready Gold artifacts. The ML notebook consumes that engineered dataset and produces model KPIs that are integrated back into reporting outputs.
