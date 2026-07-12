#!/usr/bin/env bash
# ==============================================================================
# Enterprise Banking MLOps Platform - Deployment Orchestrator
# ==============================================================================

set -euo pipefail

echo "==> Step 1: Provisioning AWS Cloud Infrastructure via Terraform..."
cd infrastructure/terraform
terraform init
terraform apply -auto-approve

echo "==> Step 2: Extracting outputs and configuring Kubeconfig..."
CLUSTER_NAME=$(terraform output -raw eks_cluster_name)
AWS_REGION=$(terraform output -raw aws_region 2>/dev/null || echo "us-east-1")
aws eks update-kubeconfig --region "$AWS_REGION" --name "$CLUSTER_NAME"

echo "==> Step 3: Bootstrapping Kubernetes Namespaces..."
cd ../../kubernetes
kubectl apply -f namespaces/namespaces.yaml

echo "==> Step 4: Provisioning Storage Classes..."
kubectl apply -f storage/storage-class.yaml

echo "==> Step 5: Provisioning Core Services (Postgres, MLflow, Airflow)..."
kubectl apply -f postgres/postgres.yaml
kubectl apply -f mlflow/mlflow.yaml
kubectl apply -f airflow/airflow.yaml

echo "==> Step 6: Deploying GitOps Controller (ArgoCD)..."
kubectl apply -f argocd/argocd-install.yaml

echo "==> Step 7: Deploying Unified Ingress Rules..."
kubectl apply -f ingress/ingress.yaml

echo "==> Step 8: Initializing ArgoCD Projects and Applications..."
cd ../argocd
kubectl apply -f projects/mlops-project.yaml
kubectl apply -f app-of-apps/root-app.yaml

echo "==> MLOps Platform successfully deployed! Access endpoints via ingress routing."
