#  Setup Guide

## 1. Prerequisites

- Active Azure Subscription
- Azure CLI installed (`az --version`)
- Python 3.9+
- Git
- (Optional) Azure Storage Explorer for browsing ADLS

---

## 2. Azure Resources Provisioning

Run the following Azure CLI commands to create the required resources:

```bash
# Variables
RG="rg-road-extraction"
LOCATION="westeurope"
STORAGE="stroadextraction"
ADF="adf-road-extraction"
SYNAPSE="syn-road-extraction"
DATABRICKS="dbw-road-extraction"

# Resource Group
az group create --name $RG --location $LOCATION

# Storage Account (ADLS Gen2)
az storage account create \
  --name $STORAGE \
  --resource-group $RG \
  --location $LOCATION \
  --sku Standard_LRS \
  --kind StorageV2 \
  --hierarchical-namespace true

# Create containers
az storage fs create --name bronze --account-name $STORAGE
az storage fs create --name silver --account-name $STORAGE
az storage fs create --name gold --account-name $STORAGE

# Data Factory
az datafactory create --name $ADF --resource-group $RG --location $LOCATION

# Databricks (use the Azure portal for full configuration)
# Synapse (use the Azure portal for full configuration)
```

---

## 3. Local Environment Setup

```bash
# Clone the repo
git clone https://github.com/<your-org>/road-extraction-project.git
cd road-extraction-project

# Create virtual environment
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env with your Azure credentials
```

---

## 4. Member-Specific Setup

Each member should follow the README in their own folder:

- **Member 1:** `member1_ingestion/README.md`
- **Member 2:** `member2_processing/README.md`
- **Member 3:** `member3_modeling/README.md`
- **Member 4:** `member4_orchestration/README.md`

---

## 5. Verify Setup

```bash
# Run the test suite
pytest tests/

# Verify Azure connection
az account show
```

---

## 6. Branching Workflow

```bash
# Create your feature branch
git checkout -b feature/member1-ingestion

# Make changes, commit, push
git add .
git commit -m "feat: add Sentinel ingestion pipeline"
git push origin feature/member1-ingestion

# Open a Pull Request on GitHub
```
