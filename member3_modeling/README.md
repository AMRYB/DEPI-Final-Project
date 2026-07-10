#  Member 3 — Data Modeling & Map Update Engineer

##  Responsibility
Design the data warehouse schema in Synapse, detect changes between newly extracted roads and the existing map, and produce the updated **Gold Layer**.

---

##  Deliverables
-  Star schema in Azure Synapse (dim_roads, fact_road_changes, etc.)
-  Stored procedures for change detection and spatial joins
-  Versioned road geometries (slowly changing dimensions)
-  Updated map layer with NEW / MODIFIED / REMOVED classifications

---

##  Folder Structure

```
member3_modeling/
├── synapse/
│   ├── ddl/                  # Table definitions
│   ├── stored_procedures/    # Change detection & updates
│   └── views/                # Reporting views
└── change_detection/         # Python comparison logic
```

---

##  Tasks

1. **Schema Design**
   - Star schema with road dimension and change fact
   - Use SCD Type 2 to keep road history
2. **Change Detection**
   - Spatial overlay between new vectors and existing OSM roads
   - Buffer-based matching (e.g., 10m tolerance)
   - Classify: NEW / MODIFIED / REMOVED
3. **Update Gold Layer**
   - Insert new roads
   - Mark modified roads (new version, expire old)
   - Mark removed roads as inactive
4. **Quality Checks**
   - Geometry validity
   - No duplicate roads
   - Confidence threshold filtering

---

##  Input from Member 2
**Location:** `data/silver/road_vectors/*.geojson`

##  Handoff to Member 4
**Location:**
- Synapse: `gold.dim_roads`, `gold.fact_road_changes`
- Files: `data/gold/updated_maps/*.geojson`

---

##  Testing
```bash
pytest tests/test_modeling.py
```
