# Data Lake Storage Structure

This folder represents the structure of the ADLS Gen2 data lake.
The actual data is stored in Azure, not in Git.

- `bronze/` — Raw satellite images (Member 1)
- `silver/` — Processed images & ML output (Member 2)
- `gold/` — Updated map layer (Member 3)
