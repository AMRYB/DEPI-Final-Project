from __future__ import annotations
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
AZURE_ROOT = ROOT / 'microsoft_azure'
REQUIRED_FILES = ['README.md', 'architecture/microsoft_cloud_architecture.md', 'adf/pipelines/pl_eurosat_medallion_pipeline.json', 'adf/linked_services/ls_adls_eurosat.json', 'adf/linked_services/ls_databricks_eurosat.json', 'adf/linked_services/ls_keyvault_eurosat.json', 'adf/linked_services/ls_synapse_eurosat.json', 'adf/datasets/ds_adls_eurosat_raw.json', 'adf/datasets/ds_adls_eurosat_quality_report.json', 'adf/datasets/ds_adls_eurosat_gold_outputs.json', 'synapse/ddl/create_eurosat_gold_schema.sql', 'synapse/stored_procedures/sp_load_eurosat_gold.sql', 'powerbi/eurosat_dashboard_spec.md', 'deployment/main.bicep']

def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)

def read(relative_path: str) -> str:
    return (AZURE_ROOT / relative_path).read_text(encoding='utf-8')

def load_json(relative_path: str) -> dict:
    return json.loads(read(relative_path))

def validate_required_files() -> None:
    missing = [path for path in REQUIRED_FILES if not (AZURE_ROOT / path).exists()]
    assert_true(not missing, f'Missing Microsoft Azure files: {missing}')

def validate_adf_artifacts() -> None:
    pipeline = load_json('adf/pipelines/pl_eurosat_medallion_pipeline.json')
    assert_true(pipeline['name'] == 'pl_eurosat_medallion_pipeline', 'ADF pipeline name mismatch')
    activities = pipeline['properties']['activities']
    assert_true(len(activities) >= 5, 'ADF pipeline should include all major stages')
    activity_types = {activity['type'] for activity in activities}
    assert_true('GetMetadata' in activity_types, 'ADF pipeline missing GetMetadata')
    assert_true('DatabricksNotebook' in activity_types, 'ADF pipeline missing Databricks notebook activity')
    assert_true('SqlServerStoredProcedure' in activity_types, 'ADF pipeline missing Synapse load activity')
    assert_true('WebActivity' in activity_types, 'ADF pipeline missing Power BI refresh activity')
    for relative_path in REQUIRED_FILES:
        if relative_path.startswith('adf/') and relative_path.endswith('.json'):
            load_json(relative_path)

def validate_synapse_artifacts() -> None:
    ddl = read('synapse/ddl/create_eurosat_gold_schema.sql').lower()
    procedure = read('synapse/stored_procedures/sp_load_eurosat_gold.sql').lower()
    for expected in ['create schema gold', 'gold.dimeurosatclass', 'gold.facteurosatsplit', 'gold.factmodelperformance', 'gold.factprojectkpi', 'gold.vw_eurosatdashboard']:
        assert_true(expected in ddl, f'Synapse DDL missing {expected}')
    assert_true('create or alter procedure gold.sp_load_eurosat_gold' in procedure, 'Synapse procedure missing')

def validate_powerbi_and_bicep() -> None:
    powerbi = read('powerbi/eurosat_dashboard_spec.md').lower()
    bicep = read('deployment/main.bicep')
    for expected in ['power bi', 'synapse', 'test accuracy', 'tta test accuracy', 'data quality']:
        assert_true(expected in powerbi, f'Power BI spec missing {expected}')
    for expected in ['Microsoft.Storage/storageAccounts', 'Microsoft.DataFactory/factories', 'Microsoft.Synapse/workspaces', 'Microsoft.KeyVault/vaults']:
        assert_true(expected in bicep, f'Bicep template missing {expected}')

def main() -> None:
    checks = [validate_required_files, validate_adf_artifacts, validate_synapse_artifacts, validate_powerbi_and_bicep]
    for check in checks:
        check()
        print(f'OK: {check.__name__}')
    print('Microsoft Azure validation passed.')
if __name__ == '__main__':
    main()
