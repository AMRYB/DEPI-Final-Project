"""
MLflow Model Registry Helper
-----------------------------
Utilities to register, promote, and load models from the MLflow registry.
"""

import mlflow
from mlflow.tracking import MlflowClient


def register_model(run_id: str, model_name: str = "road_unet") -> int:
    """Register a model from a run to the MLflow registry."""
    model_uri = f"runs:/{run_id}/model"
    result = mlflow.register_model(model_uri, model_name)
    print(f"✅ Registered {model_name} v{result.version}")
    return result.version


def promote_to_production(model_name: str, version: int):
    """Move a model version to Production stage."""
    client = MlflowClient()
    client.transition_model_version_stage(
        name=model_name,
        version=version,
        stage="Production",
        archive_existing_versions=True,
    )
    print(f"🚀 {model_name} v{version} promoted to Production")


def load_production_model(model_name: str = "road_unet"):
    """Load the current production model."""
    return mlflow.pytorch.load_model(f"models:/{model_name}/Production")


def list_versions(model_name: str = "road_unet"):
    """List all versions of a registered model."""
    client = MlflowClient()
    versions = client.search_model_versions(f"name='{model_name}'")
    for v in versions:
        print(f"v{v.version} | stage={v.current_stage} | run_id={v.run_id}")
    return versions


if __name__ == "__main__":
    list_versions("road_unet")
