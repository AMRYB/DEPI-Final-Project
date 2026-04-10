# 🛰️ Road Extraction & Map Updating from Satellite Images

A Microsoft Azure Data Engineering project that automates road extraction from satellite/aerial imagery and updates map data using a Medallion Architecture (Bronze → Silver → Gold).

---

## 📋 Project Overview

This project ingests satellite imagery from multiple providers (Sentinel-2, Maxar, Planet), processes them through a deep learning model (U-Net) to extract road networks, detects changes against existing maps (OpenStreetMap), and visualizes the results on a Power BI dashboard.

---

## 🏗️ Architecture

```
Satellite Images  →  [Bronze]  →  [Silver]  →  [Gold]  →  Map Updates + Dashboard
   (Sentinel-2/         Raw         Processed     Road
    Maxar/Planet)      Images       + ML Output   Vectors
```

**Tech Stack:**
- **Storage:** Azure Data Lake Storage Gen2
- **Orchestration:** Azure Data Factory
- **Processing & ML:** Azure Databricks + Azure Machine Learning
- **Data Warehouse:** Azure Synapse Analytics
- **Visualization:** Power BI
- **DevOps:** Azure DevOps + GitHub Actions
- **Monitoring:** Azure Monitor + Log Analytics

---

## 👥 Team Structure

| Member | Role | Folder |
|--------|------|--------|
| Member 1 | Data Ingestion Engineer | `member1_ingestion/` |
| Member 2 | Data Processing & ML Engineer | `member2_processing/` |
| Member 3 | Data Modeling & Map Update Engineer | `member3_modeling/` |
| Member 4 | Orchestration, Visualization & DevOps Engineer | `member4_orchestration/` |

---

## 📁 Project Structure

```
road-extraction-project/
├── docs/                      # Documentation
├── config/                    # Shared configurations
├── member1_ingestion/         # Bronze Layer - Raw image ingestion
├── member2_processing/        # Silver Layer - ML processing
├── member3_modeling/          # Gold Layer - Data warehouse
├── member4_orchestration/     # Orchestration + Dashboard + DevOps
├── data/                      # ADLS Gen2 structure
└── tests/                     # Unit & integration tests
```

---

## 🚀 Getting Started

### Prerequisites
- Azure Subscription with the following resources provisioned:
  - Azure Data Lake Storage Gen2
  - Azure Data Factory
  - Azure Databricks Workspace
  - Azure Synapse Analytics
  - Azure Machine Learning Workspace
- Python 3.9+
- Azure CLI

### Setup
1. Clone the repository:
   ```bash
   git clone https://github.com/<your-org>/road-extraction-project.git
   cd road-extraction-project
   ```
2. Copy the environment template:
   ```bash
   cp .env.example .env
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Follow the detailed setup guide in `docs/setup_guide.md`

---

## 🔄 Workflow

1. **Member 1** ingests raw satellite images → `data/bronze/`
2. **Member 2** processes images & runs ML inference → `data/silver/`
3. **Member 3** detects changes & updates the warehouse → `data/gold/`
4. **Member 4** orchestrates everything & visualizes results

---

## 🌿 Branching Strategy

- `main` → Protected, production-ready code
- `develop` → Integration branch
- `feature/member<N>-<task>` → Individual feature branches
- All merges to `main` require Pull Request approval

---

## 📊 Deliverables

- ✅ End-to-end automated pipeline
- ✅ Trained U-Net road segmentation model
- ✅ Updated map layer with change detection
- ✅ Power BI dashboard for monitoring
- ✅ CI/CD pipeline + monitoring & alerts

---

## 📅 Timeline

| Week | Phase |
|------|-------|
| 1–2 | Environment setup + POC per member |
| 3–5 | Parallel development of each layer |
| 6–7 | Integration + end-to-end testing |
| 8 | Documentation + dashboard + presentation |

---

## 📄 License

This project is for educational purposes.
