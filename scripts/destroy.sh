#!/usr/bin/env bash
# ==============================================================================
# Enterprise Banking MLOps Platform - Teardown Script
# ==============================================================================

set -euo pipefail

echo "==> Step 1: Deleting GitOps root applications..."
cd argocd
kubectl delete -f app-of-apps/root-app.yaml --ignore-not-found=true
kubectl delete -f projects/mlops-project.yaml --ignore-not-found=true

echo "==> Step 2: Deleting all Kubernetes deployments and namespaces..."
cd ../kubernetes
kubectl delete -f ingress/ingress.yaml --ignore-not-found=true
kubectl delete -f airflow/airflow.yaml --ignore-not-found=true
kubectl delete -f mlflow/mlflow.yaml --ignore-not-found=true
kubectl delete -f postgres/postgres.yaml --ignore-not-found=true
kubectl delete -f argocd/argocd-install.yaml --ignore-not-found=true
kubectl delete -f namespaces/namespaces.yaml --ignore-not-found=true

echo "==> Step 3: Destroying Cloud Assets via Terraform..."
cd ../infrastructure/terraform
terraform destroy -auto-approve

echo "==> Teardown complete. All AWS and EKS resources have been deleted."
