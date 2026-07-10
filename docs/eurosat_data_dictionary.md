# EuroSAT Pipeline Data Dictionary

## Bronze: `image_manifest.csv`

| Column | Type | Description |
| --- | --- | --- |
| `image_id` | string | Stable SHA1-based image identifier |
| `source_system` | string | Dataset source, usually `kaggle_eurosat` |
| `class_name` | string | EuroSAT land-use class |
| `file_name` | string | Original image file name |
| `file_extension` | string | Image extension |
| `file_size_bytes` | integer | Source file size |
| `source_path` | string | Full source path |
| `ingested_at_utc` | timestamp | Pipeline ingestion timestamp |

## Silver: `data_quality_report.json`

| Field | Type | Description |
| --- | --- | --- |
| `row_count` | integer | Number of image records |
| `class_count` | integer | Number of observed classes |
| `class_distribution` | object | Image count by class |
| `missing_file_count` | integer | Records whose source path does not exist |
| `empty_file_count` | integer | Records with zero-byte images |
| `duplicate_image_id_count` | integer | Duplicate generated image IDs |
| `unexpected_classes` | array | Classes outside the EuroSAT class list |
| `missing_expected_classes` | array | Expected EuroSAT classes absent from the run |
| `passed` | boolean | Whether the quality gate passed |

## Silver: `dataset_split.csv`

| Column | Type | Description |
| --- | --- | --- |
| `image_id` | string | Stable image identifier |
| `class_name` | string | EuroSAT class |
| `split` | string | `train`, `validation`, or `test` |
| `source_path` | string | Full source image path |

## Gold: `class_distribution.csv`

| Column | Type | Description |
| --- | --- | --- |
| `class_name` | string | EuroSAT class |
| `train_count` | integer | Training images |
| `validation_count` | integer | Validation images |
| `test_count` | integer | Test images |
| `total_count` | integer | Total images |

## Gold: `model_performance_by_class.csv`

| Column | Type | Description |
| --- | --- | --- |
| `class_name` | string | EuroSAT class |
| `precision` | float | Classification precision |
| `recall` | float | Classification recall |
| `f1_score` | float | F1-score |
| `support` | integer | Test records for that class |

## Gold: `project_kpis.json`

| Field | Type | Description |
| --- | --- | --- |
| `dataset_images` | integer | Total records processed |
| `dataset_classes` | integer | Total classes processed |
| `best_validation_accuracy` | float | Best validation accuracy from ML stage |
| `test_accuracy` | float | Test accuracy |
| `tta_test_accuracy` | float | Test-time augmentation accuracy |
| `test_top3_accuracy` | float | Top-3 test accuracy |
