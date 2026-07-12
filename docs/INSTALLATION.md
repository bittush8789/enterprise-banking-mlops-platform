# Installation Guide

This document describes how to deploy the Enterprise Banking MLOps Platform from scratch across local and cloud environments.

---

## 1. Local Development Setup

To run model training, testing, and FastAPI servers locally:

### Prerequisites
*   Python 3.10+
*   Docker installed locally

### Setup Environment
```bash
# Clone the repository
git clone https://github.com/enterprise-banking/mlops-platform.git
cd mlops-platform

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate

# Install required packages
pip install -r applications/fraud-detection/requirements.txt
```

### Run Tests and Server Locally
```bash
# Run pytest unit tests
cd applications/fraud-detection
PYTHONPATH=. pytest tests/

# Run FastAPI server locally
MODEL_PATH=models/model.joblib uvicorn inference.predict:app --host 0.0.0.0 --port 8000
```

---

## 2. AWS & Infrastructure Setup (Terraform)

Deploy VPC, EKS cluster, ECR, RDS Postgres, and S3:

### Step 1: Configure AWS CLI Credentials
Ensure your terminal has access to your AWS account:
```bash
aws configure
```

### Step 2: Initialize and Run Terraform
```bash
cd infrastructure/terraform

# Initialize providers
terraform init

# Plan deployments
terraform plan

# Apply changes to AWS
terraform apply -auto-approve
```
*Note: Make sure to rename `terraform.tfvars.example` to `terraform.tfvars` and set appropriate passwords.*

---

## 3. Kubernetes & Application Deployment

Once EKS is created, connect to the cluster and deploy the Kubernetes components:

### Step 1: Configure kubectl context
```bash
aws eks update-kubeconfig --region us-east-1 --name banking-mlops-cluster
```

### Step 2: Create Namespaces
```bash
kubectl apply -f kubernetes/namespaces/namespaces.yaml
```

### Step 3: Deploy PostgreSQL Database
```bash
kubectl apply -f kubernetes/postgres/postgres.yaml
```

### Step 4: Deploy MLflow Tracking Server
```bash
kubectl apply -f kubernetes/mlflow/mlflow.yaml
```

### Step 5: Deploy Apache Airflow
```bash
kubectl apply -f kubernetes/airflow/airflow.yaml
```

### Step 6: Deploy ArgoCD
```bash
kubectl apply -f kubernetes/argocd/argocd-install.yaml
```

### Step 7: Apply ArgoCD App Projects and Applications
```bash
kubectl apply -f argocd/projects/mlops-project.yaml
kubectl apply -f argocd/app-of-apps/root-app.yaml
```

This bootstraps KServe, Prometheus, Grafana, Loki, and the Fraud Detection application automatically.
