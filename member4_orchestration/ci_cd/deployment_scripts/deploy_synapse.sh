#!/bin/bash
# Deploy Synapse SQL objects (DDL, stored procedures, views)
set -e
ENV=$1

RG="rg-road-extraction-$ENV"
SYNAPSE="syn-road-extraction-$ENV"
SQL_POOL="sqlpool_$ENV"

echo "Deploying Synapse SQL to $ENV..."

# Deploy in order: DDL → stored procedures → views
for sql_dir in member3_modeling/synapse/ddl \
               member3_modeling/synapse/stored_procedures \
               member3_modeling/synapse/views; do
    for sql in "$sql_dir"/*.sql; do
        echo "Executing: $(basename "$sql")"
        sqlcmd -S "${SYNAPSE}.sql.azuresynapse.net" \
               -d "$SQL_POOL" \
               -G \
               -i "$sql"
    done
done

echo "Synapse deployment to $ENV complete"
