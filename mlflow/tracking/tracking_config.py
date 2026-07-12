import os
import mlflow

def configure_mlflow_tracking():
    """
    Programmatically sets up tracking URIs and default parameters for MLflow.
    """
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow-service:5000")
    mlflow.set_tracking_uri(tracking_uri)
    print(f"MLflow Tracking URI has been set to: {tracking_uri}")
    
    experiment_name = "Fraud_Detection_System"
    try:
        mlflow.create_experiment(experiment_name)
        print(f"Created new MLflow experiment: {experiment_name}")
    except Exception:
        # Experiment already exists
        print(f"MLflow Experiment '{experiment_name}' already active.")
    
    mlflow.set_experiment(experiment_name)

if __name__ == "__main__":
    configure_mlflow_tracking()
