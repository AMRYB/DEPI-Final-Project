# Kaggle Run Guide

This guide reproduces the final EuroSAT training run on Kaggle.

## 1. Create the Kaggle Notebook

Open Kaggle, create a new notebook, and upload:

```text
notebooks/eurosat_efficientnetv2_kaggle.ipynb
```

## 2. Add Dataset

Use **Add Data** and search for:

```text
apollo2506/eurosat-dataset
```

The notebook automatically searches under:

```text
/kaggle/input/eurosat-dataset
```

If Kaggle changes the mounted path, the notebook falls back to scanning `/kaggle/input`.

## 3. Runtime Settings

Recommended settings:

- Accelerator: GPU
- Internet: On for the first run
- Persistence: Save output after successful training

Internet is needed to download ImageNet pretrained EfficientNetV2 weights.

## 4. Run All

Run the whole notebook. The expected outputs are:

```text
/kaggle/working/eurosat_efficientnetv2b0_best.weights.h5
/kaggle/working/eurosat_efficientnetv2b0_final.keras
/kaggle/working/eurosat_label_map.json
```

## 5. Download Artifacts

Download the `.keras` model and `eurosat_label_map.json` from Kaggle output if you want to run local inference or the Streamlit demo.

## 6. Accuracy Target

The recorded run reached:

- Test accuracy: 96.17%
- TTA test accuracy: 96.72%
- Test top-3 accuracy: 99.88%

For a possible improvement, set `MODEL_VARIANT = "B1"`, `"B2"`, or `"S"` in the notebook and train again with GPU.
