"""
Tests for Member 3 - Data Modeling
"""

import os
import pytest


def test_ddl_files_exist():
    """All required DDL files must exist."""
    required = ["dim_roads.sql", "dim_regions.sql",
                "dim_time.sql", "fact_road_changes.sql"]
    ddl_dir = "member3_modeling/synapse/ddl"
    for f in required:
        assert os.path.exists(os.path.join(ddl_dir, f)), f"Missing {f}"


def test_stored_procedures_exist():
    """All required stored procedures must exist."""
    required = ["sp_change_detection.sql", "sp_spatial_join.sql",
                "sp_update_gold_layer.sql"]
    sp_dir = "member3_modeling/synapse/stored_procedures"
    for f in required:
        assert os.path.exists(os.path.join(sp_dir, f)), f"Missing {f}"


def test_dim_roads_has_scd_columns():
    """dim_roads must support SCD Type 2."""
    with open("member3_modeling/synapse/ddl/dim_roads.sql") as f:
        content = f.read().lower()
    assert "valid_from" in content
    assert "valid_to" in content
    assert "is_current" in content


def test_fact_table_has_required_columns():
    """fact_road_changes must have core measure columns."""
    with open("member3_modeling/synapse/ddl/fact_road_changes.sql") as f:
        content = f.read().lower()
    for col in ["change_type", "road_sk", "region_sk",
                "date_sk", "confidence"]:
        assert col in content, f"Missing column: {col}"


def test_change_types_are_valid():
    """Change detection should support NEW / MODIFIED / REMOVED."""
    with open("member3_modeling/synapse/stored_procedures/sp_change_detection.sql") as f:
        content = f.read()
    for change_type in ["'NEW'", "'MODIFIED'", "'REMOVED'"]:
        assert change_type in content, f"Missing change type: {change_type}"
