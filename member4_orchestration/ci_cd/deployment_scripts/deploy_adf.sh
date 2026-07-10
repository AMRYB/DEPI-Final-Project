#!/bin/bash
# ============================================================
# Deploy ADF pipelines to a target environment
# Usage: bash deploy_adf.sh <env>
# ============================================================

set -e
ENV=$1

if [[ "$ENV" != "dev" && "$ENV" != "prod" ]]; then
    echo "Usage: $0 <dev|prod>"
    exit 1
fi

RG="rg-road-extraction-$ENV"
ADF="adf-road-extraction-$ENV"

echo "Deploying to $ENV environment..."

# Deploy linked services
for ls in member1_ingestion/linked_services/*.json; do
    name=$(basename "$ls" .json)
    echo "Deploying linked service: $name"
    az datafactory linked-service create \
        --resource-group "$RG" \
        --factory-name "$ADF" \
        --linked-service-name "$name" \
        --properties "@$ls"
done

# Deploy datasets
for ds in member1_ingestion/datasets/*.json; do
    name=$(basename "$ds" .json)
    echo "Deploying dataset: $name"
    az datafactory dataset create \
        --resource-group "$RG" \
        --factory-name "$ADF" \
        --dataset-name "$name" \
        --properties "@$ds"
done

# Deploy pipelines
for pl in member1_ingestion/adf_pipelines/*.json member4_orchestration/master_pipeline/*.json; do
    name=$(basename "$pl" .json)
    echo "Deploying pipeline: $name"
    az datafactory pipeline create \
        --resource-group "$RG" \
        --factory-name "$ADF" \
        --name "$name" \
        --pipeline "@$pl"
done

echo "ADF deployment to $ENV complete"
