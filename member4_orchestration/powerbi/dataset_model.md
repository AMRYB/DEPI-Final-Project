#  Power BI Dashboard - Data Model

## Overview
The dashboard consumes the `gold.vw_road_updates` view from Synapse via DirectQuery for near real-time insights.

---

## Data Source
- **Type:** Azure Synapse Analytics
- **Connection:** DirectQuery
- **Server:** `syn-road-extraction-prod.sql.azuresynapse.net`
- **Database:** `sqlpool_prod`
- **Authentication:** Azure AD with service principal

---

## Tables Used

### Primary
- `gold.vw_road_updates` — Main reporting view

### Supporting
- `gold.dim_roads` — Current road inventory
- `gold.dim_regions` — Regional boundaries
- `gold.dim_time` — Date dimension
- `gold.fact_road_changes` — Raw change facts

---

## Measures (DAX)

```dax
Total Roads Detected =
    DISTINCTCOUNT(vw_road_updates[change_id])

New Roads This Month =
    CALCULATE(
        [Total Roads Detected],
        vw_road_updates[change_type] = "NEW",
        DATESMTD(vw_road_updates[change_date])
    )

Total Length Added (km) =
    DIVIDE(
        SUMX(
            FILTER(vw_road_updates, vw_road_updates[change_type] = "NEW"),
            vw_road_updates[length_after_m]
        ),
        1000
    )

Coverage Pct =
    DIVIDE([Roads with High Confidence], [Total Roads Detected]) * 100

Roads with High Confidence =
    CALCULATE([Total Roads Detected], vw_road_updates[confidence] >= 0.85)

Avg Model Confidence =
    AVERAGE(vw_road_updates[confidence])
```

---

## Dashboard Pages

### Page 1 - Executive Summary
- KPI cards: Total roads, new this month, total length added (km)
- Map of new road additions
- Trend chart: changes over time

### Page 2 - Regional Analysis
- Bar chart: Changes by region
- Heatmap: Density of road changes
- Drilldown table by region

### Page 3 - Model Performance
- Line chart: IoU and F1 over time
- Confidence distribution histogram
- Accuracy by region

### Page 4 - Operations
- Pipeline success rate
- Data freshness indicator
- Cost breakdown
- Recent failures table

---

## Refresh Schedule
- DirectQuery for live data
- Aggregation tables refreshed every 4 hours
- Triggered automatically by ADF master pipeline (step 11)
