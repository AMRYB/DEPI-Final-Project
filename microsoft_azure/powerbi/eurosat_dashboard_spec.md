# Power BI Dashboard Specification

## Dataset

Power BI connects to Azure Synapse Analytics and imports or DirectQueries:

- `gold.vw_EuroSATDashboard`
- `gold.FactProjectKpi`

## Pages

### 1. Executive Summary

Cards:

- Total images processed
- Number of classes
- Data quality status
- Test accuracy
- TTA test accuracy
- Top-3 accuracy

### 2. Dataset Quality

Visuals:

- Bar chart: images by class
- Bar chart: train/validation/test split by class
- Table: quality checks and pass/fail state

### 3. Model Performance

Visuals:

- Matrix: precision, recall, F1-score by class
- Bar chart: F1-score by class
- Cards: best validation accuracy, test accuracy, TTA accuracy

### 4. Pipeline Monitoring

Visuals:

- Last ADF run status
- Last Gold load timestamp
- Row count processed
- Class count processed

## Measures

```DAX
Total Images = SUM('gold vw_EuroSATDashboard'[total_count])

Average F1 = AVERAGE('gold vw_EuroSATDashboard'[f1_score])

Test Accuracy = MAX('gold FactProjectKpi'[test_accuracy])

TTA Test Accuracy = MAX('gold FactProjectKpi'[tta_test_accuracy])
```

## Local Equivalent

For the local submission, the same dashboard concept is represented by:

```text
reports/eurosat_data_engineering_dashboard.html
```
