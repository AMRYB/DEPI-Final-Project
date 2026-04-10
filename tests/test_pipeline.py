"""
Tests for Member 4 - Orchestration & Pipeline
"""

import json
import os
import pytest


def test_master_pipeline_exists():
    """End-to-end pipeline JSON must exist and be valid."""
    path = "member4_orchestration/master_pipeline/pl_end_to_end.json"
    assert os.path.exists(path)
    with open(path) as f:
        data = json.load(f)
    assert "activities" in data["properties"]
    assert len(data["properties"]["activities"]) >= 5


def test_master_pipeline_has_correct_dependency_chain():
    """Activities should be properly chained via dependsOn."""
    path = "member4_orchestration/master_pipeline/pl_end_to_end.json"
    with open(path) as f:
        data = json.load(f)
    activities = data["properties"]["activities"]
    # Check that activities (other than the first) have dependencies
    for activity in activities[1:]:
        assert "dependsOn" in activity, \
            f"Activity {activity['name']} must depend on a previous step"


def test_alerts_config_valid():
    """Alerts config must be valid JSON with required structure."""
    path = "member4_orchestration/monitoring/alerts_config.json"
    with open(path) as f:
        data = json.load(f)
    assert "alerts" in data
    for alert in data["alerts"]:
        assert "name" in alert
        assert "severity" in alert
        assert "actions" in alert


def test_cicd_pipeline_has_stages():
    """Azure DevOps YAML must have build and deploy stages."""
    path = "member4_orchestration/ci_cd/azure-pipelines.yml"
    assert os.path.exists(path)
    with open(path) as f:
        content = f.read()
    assert "Build" in content
    assert "DeployDev" in content
    assert "DeployProd" in content


def test_deployment_scripts_executable():
    """Deployment scripts should exist for ADF, Synapse, and Databricks."""
    scripts = ["deploy_adf.sh", "deploy_synapse.sh", "deploy_databricks.sh"]
    script_dir = "member4_orchestration/ci_cd/deployment_scripts"
    for s in scripts:
        assert os.path.exists(os.path.join(script_dir, s)), f"Missing {s}"
