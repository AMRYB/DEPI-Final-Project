#  Member 2 — Data Processing & ML Engineer

##  Responsibility
Process raw satellite images and run a deep learning model to extract road networks. Outputs land in the **Silver Layer**.

---

##  Deliverables
-  Databricks notebooks for preprocessing pipeline
-  Trained U-Net model for road segmentation
-  Raster-to-vector conversion logic
-  MLflow model registry with versioning
-  Evaluation metrics (IoU, F1-score, Precision, Recall)

---

##  Folder Structure

```
member2_processing/
├── notebooks/         # Databricks notebooks
├── ml_model/          # Model code & training scripts
└── utils/             # Geospatial & image utilities
```

---

##  Tasks

1. **Preprocessing**
   - Tile large images into 512×512 patches
   - Normalize pixel values
   - Apply cloud masking
2. **ML Inference**
   - Load registered U-Net model from MLflow
   - Run inference on tiles
   - Produce binary road segmentation masks
3. **Vectorization**
   - Convert raster masks to vector geometries (LineStrings)
   - Filter by minimum length
   - Classify road type (heuristic or learned)
4. **Quality Evaluation**
   - Compute IoU vs ground truth
   - Log metrics to MLflow

---

##  Input from Member 1
**Location:** `data/bronze/images/{region}/{year}/{month}/*.tif`
**Format:** GeoTIFF

##  Handoff to Member 3
**Location:**
- Masks: `data/silver/road_masks/...`
- Vectors: `data/silver/road_vectors/*.geojson`

**Format:** GeoTIFF masks + GeoJSON LineStrings

---

##  Testing
```bash
pytest tests/test_processing.py
```
