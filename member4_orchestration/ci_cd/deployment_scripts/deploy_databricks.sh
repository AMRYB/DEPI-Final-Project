#!/bin/bash
# Deploy Databricks notebooks
set -e
ENV=$1

WORKSPACE_URL="https://dbw-road-extraction-$ENV.azuredatabricks.net"
TARGET_PATH="/road-extraction"

echo "Deploying Databricks notebooks to $ENV..."

# Import notebooks
for nb in member2_processing/notebooks/*.py; do
    name=$(basename "$nb" .py)
    echo "Importing notebook: $name"
    databricks workspace import \
        --language PYTHON \
        --format SOURCE \
        --overwrite \
        "$nb" \
        "$TARGET_PATH/$name"
done

# Import ML model code
for py in member2_processing/ml_model/*.py member2_processing/utils/*.py; do
    name=$(basename "$py" .py)
    rel_dir=$(dirname "$py" | sed 's|member2_processing/||')
    databricks workspace import \
        --language PYTHON \
        --format SOURCE \
        --overwrite \
        "$py" \
        "$TARGET_PATH/$rel_dir/$name"
done

echo "Databricks deployment to $ENV complete"
