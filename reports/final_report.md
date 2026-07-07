# Final Report: EuroSAT Land-Use Classification

## Objective

Build a satellite image classifier that predicts land-use and land-cover classes from EuroSAT RGB images. The project is designed to run on Kaggle with GPU acceleration and produce a reusable trained model for inference.

## Dataset

- Source: `apollo2506/eurosat-dataset`
- Image type: RGB satellite image patches
- Total images: 27,000
- Number of classes: 10
- Split:
  - Train: 18,900
  - Validation: 4,050
  - Test: 4,050

## Approach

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

- Executed Kaggle notebook: `notebooks/eurosat_efficientnetv2_kaggle.ipynb`
- Metrics JSON: `reports/eurosat_metrics.json`
- Classification report: `reports/classification_report.csv`
- Inference script: `src/eurosat_predict.py`
- Streamlit demo scaffold: `app/streamlit_app.py`
- Kaggle reproduction guide: `docs/kaggle_run_guide.md`

## Conclusion

The project reaches strong test performance on EuroSAT using a compact pretrained EfficientNetV2 model. The notebook is reproducible on Kaggle, and the exported model can be used locally or inside a lightweight demo app.
