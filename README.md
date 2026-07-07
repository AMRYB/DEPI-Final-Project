# DEPI Final Project - EuroSAT Land-Use Classification

This repository contains a completed satellite image classification project built on the Kaggle EuroSAT dataset. The main deliverable is a Kaggle-ready notebook that trains an EfficientNetV2 model with transfer learning, fine-tuning, and test-time augmentation.

## Project Summary

EuroSAT contains Sentinel-2 satellite image patches grouped into 10 land-use and land-cover classes. The project trains a high-accuracy image classifier and exports reusable model artifacts for inference.

Dataset: [apollo2506/eurosat-dataset](https://www.kaggle.com/datasets/apollo2506/eurosat-dataset)

## Current Results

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

The executed notebook is available at:

`notebooks/eurosat_efficientnetv2_kaggle.ipynb`

Detailed metrics are saved in:

- `reports/eurosat_metrics.json`
- `reports/classification_report.csv`
- `reports/final_report.md`

## Repository Structure

```text
notebooks/
  eurosat_efficientnetv2_kaggle.ipynb   # Executed Kaggle notebook

reports/
  eurosat_metrics.json                  # Parsed metrics from the run
  classification_report.csv             # Per-class precision/recall/F1
  final_report.md                       # Final project write-up

src/
  eurosat_predict.py                    # Local inference script for exported model

app/
  streamlit_app.py                      # Simple upload-and-predict demo

docs/
  kaggle_run_guide.md                   # How to reproduce the Kaggle training run
```

The older Azure road-extraction folders are kept in the repository as an optional cloud data-engineering blueprint. The finished ML deliverable in this version is the EuroSAT classification workflow.

## How to Run on Kaggle

1. Open Kaggle and create a new notebook.
2. Add the dataset: `apollo2506/eurosat-dataset`.
3. Upload or open `notebooks/eurosat_efficientnetv2_kaggle.ipynb`.
4. Enable GPU from notebook settings.
5. Enable Internet for the first run so ImageNet weights can be downloaded.
6. Run all cells.

The notebook saves:

- `/kaggle/working/eurosat_efficientnetv2b0_best.weights.h5`
- `/kaggle/working/eurosat_efficientnetv2b0_final.keras`
- `/kaggle/working/eurosat_label_map.json`

## Local Inference

After downloading the saved `.keras` model and `eurosat_label_map.json` from Kaggle:

```bash
python src/eurosat_predict.py \
  --model path/to/eurosat_efficientnetv2b0_final.keras \
  --labels path/to/eurosat_label_map.json \
  --image path/to/test_image.jpg
```

To run the demo app:

```bash
streamlit run app/streamlit_app.py
```

## Classes

- AnnualCrop
- Forest
- HerbaceousVegetation
- Highway
- Industrial
- Pasture
- PermanentCrop
- Residential
- River
- SeaLake

## Project Status

Completed:

- Kaggle training notebook
- Stratified train/validation/test split
- Transfer learning with EfficientNetV2
- Fine-tuning
- Test-time augmentation
- Evaluation report
- Reusable inference script
- Demo app scaffold

Recommended next improvement:

- Try EfficientNetV2S or EfficientNetV2B2 on Kaggle for a possible accuracy lift.
- Export a small set of sample prediction images for the presentation.
- Add the downloaded final `.keras` model to a release artifact instead of committing it to Git.
