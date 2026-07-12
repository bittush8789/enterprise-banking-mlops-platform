import os
import mlflow
from mlflow.tracking import MlflowClient

def promote_model():
    """
    Connects to MLflow Registry, transitions the newest Staging model version to Production,
    and archives the old Production model.
    """
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow-service:5000")
    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient()
    
    model_name = "FraudDetectionRF"
    print(f"Connecting to MLflow Tracking Server at: {tracking_uri}")
    
    # Check if the model is registered
    try:
        versions = client.get_registered_model(model_name).latest_versions
    except Exception as e:
        print(f"Error: Model '{model_name}' not found in registry. {str(e)}")
        return

    staging_version = None
    production_version = None

    for v in versions:
        if v.current_stage == "Staging":
            staging_version = v.version
        elif v.current_stage == "Production":
            production_version = v.version

    if not staging_version:
        print("No model version found in 'Staging'. Exiting promotion workflow.")
        return

    # Archive the current Production model if it exists
    if production_version:
        print(f"Archiving current Production version: v{production_version}")
        client.transition_model_version_stage(
            name=model_name,
            version=production_version,
            stage="Archived"
        )

    # Promote the Staging model to Production
    print(f"Promoting model version v{staging_version} to 'Production'")
    client.transition_model_version_stage(
        name=model_name,
        version=staging_version,
        stage="Production"
    )
    print("Promotion workflow executed successfully.")

if __name__ == "__main__":
    promote_model()
