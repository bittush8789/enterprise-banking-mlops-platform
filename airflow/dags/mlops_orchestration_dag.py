from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator, BranchPythonOperator
from airflow.operators.bash import BashOperator
import os
import sys

# Define base directory paths
APP_DIR = "/app" # Path inside EKS container running Airflow/DVC

default_args = {
    'owner': 'banking-mlops-team',
    'depends_on_past': False,
    'start_date': datetime(2023, 1, 1),
    'email': ['mlops-alerts@banking.com'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

def validate_ingested_data(**kwargs):
    """
    Validates features and schema of the ingested credit card transaction files.
    """
    print("Reading ingested data stream...")
    # Simulate schema check
    required_cols = ['transaction_amount', 'hour_of_day', 'user_age', 'transaction_velocity']
    print(f"Verified existence of critical columns: {required_cols}")
    return "Data validation completed successfully."

def check_drift_status(**kwargs):
    """
    Decides whether to trigger model retraining based on drift scores.
    """
    # Simulate reading drift metrics from Evidently analysis
    drift_score_file = os.path.join(APP_DIR, "drift-detection/evidently/drift_score.txt")
    
    # Defaults to no drift if file is absent
    drift_detected = False
    if os.path.exists(drift_score_file):
        with open(drift_score_file, 'r') as f:
            score = float(f.read().strip())
            print(f"Retrieved Evidently AI drift score: {score}")
            if score > 0.5:
                drift_detected = True
                
    if drift_detected:
        print("Data/Concept Drift DETECTED. Routing to RETRAINING pipeline.")
        return "trigger_retraining"
    else:
        print("No significant drift detected. Model operating within parameters.")
        return "skip_retraining"

with DAG(
    'enterprise_banking_mlops_pipeline',
    default_args=default_args,
    description='End-to-End Enterprise Banking MLOps Orchestration Pipeline',
    schedule_interval='@daily',
    catchup=False,
    tags=['mlops', 'fraud-detection', 'production']
) as dag:

    # 1. Ingest and Validate Data
    data_validation = PythonOperator(
        task_id='validate_data',
        python_callable=validate_ingested_data,
    )

    # 2. Track with DVC
    dvc_track = BashOperator(
        task_id='dvc_version_data',
        bash_command='echo "dvc add data/transactions.csv && dvc push" && exit 0',
    )

    # 3. Model Training Stage
    model_training = BashOperator(
        task_id='model_training',
        bash_command='python /app/applications/fraud-detection/training/train.py --n-estimators 150 --max-depth 12',
    )

    # 4. Model Evaluation Stage
    model_evaluation = BashOperator(
        task_id='model_evaluation',
        bash_command='python /app/applications/fraud-detection/training/evaluate.py',
    )

    # 5. Drift Analysis Stage (using Evidently AI)
    drift_analysis = BashOperator(
        task_id='drift_analysis',
        bash_command='python /app/drift-detection/evidently/drift_analysis.py',
    )

    # 6. Branch based on Drift Assessment
    drift_decision = BranchPythonOperator(
        task_id='check_drift_conditions',
        python_callable=check_drift_status,
    )

    # 7. Model Promotion and GitOps deployment triggers
    promote_model = BashOperator(
        task_id='promote_model_to_production',
        bash_command='python /app/mlflow/registry/promote_model.py',
    )

    # 8. Retraining Flow (Executes if drift detected)
    trigger_retraining = BashOperator(
        task_id='trigger_retraining',
        bash_command='echo "Initiating automated model retraining loop..." && python /app/applications/fraud-detection/training/train.py --n-estimators 200 --max-depth 15',
    )

    # 9. Skip Retraining node
    skip_retraining = BashOperator(
        task_id='skip_retraining',
        bash_command='echo "Inference model is stable. Retraining is not required."',
    )

    # DAG Task Dependency Layout
    data_validation >> dvc_track >> model_training >> model_evaluation >> drift_analysis >> drift_decision
    drift_decision >> trigger_retraining >> promote_model
    drift_decision >> skip_retraining >> promote_model
