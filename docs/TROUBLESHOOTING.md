# Troubleshooting Guide

This guide covers common issues, root causes, and resolutions for components across the Enterprise Banking MLOps Platform.

---

## 1. Kubernetes Pod Errors

### Issue: Pod in `CrashLoopBackOff`
*   **Likely Cause:** Application code throws uncaught exceptions during startup, database is down, or file permissions are invalid.
*   **Resolution:**
    1.  Inspect pod termination reasons:
        ```bash
        kubectl describe pod <pod-name> -n mlops
        ```
    2.  Check stderr stream:
        ```bash
        kubectl logs <pod-name> -n mlops --previous
        ```
    3.  Common issue: If `postgres` is unavailable, Airflow Webserver / MLflow will crash. Verify the PostgreSQL statefulset is `Running`:
        ```bash
        kubectl get statefulset postgres -n mlops
        ```

### Issue: Pod in `ImagePullBackOff` or `ErrImagePull`
*   **Likely Cause:** ECR image path is incorrect, tag doesn't exist, or EKS node lacks IAM permissions to fetch ECR images.
*   **Resolution:**
    1.  Verify repository URL and tags:
        ```bash
        aws ecr describe-images --repository-name fraud-detection-service
        ```
    2.  Check node instance profile has `AmazonEC2ContainerRegistryReadOnly` policy attached.

---

## 2. Model Serving & KServe Errors

### Issue: Knative serving route not ready
*   **Likely Cause:** Istio ingress controller setup is missing or the S3 storage bucket containing the model binary is unreachable.
*   **Resolution:**
    1.  Describe the InferenceService state:
        ```bash
        kubectl describe inferenceservice fraud-detector -n kserve-serving
        ```
    2.  Check model logging storage connection errors. Verify the EKS service account role or verify that `AWS_ACCESS_KEY_ID` has access to the S3 bucket:
        ```bash
        aws s3 ls s3://banking-mlops-data-store/models/
        ```

---

## 3. Workflow & Orchestration (Airflow / MLflow)

### Issue: Airflow tasks fail to connect to MLflow
*   **Likely Cause:** MLflow service name in DNS is incorrect or the MLflow server pod is unhealthy.
*   **Resolution:**
    1.  Test connectivity from Airflow pod to MLflow:
        ```bash
        kubectl exec -it <airflow-scheduler-pod> -n mlops -- curl http://mlflow-service:5000/health
        ```
    2.  Verify environment variables in `airflow.yaml` configuration map (`AIRFLOW__DATABASE__SQL_ALCHEMY_CONN`) matches the Postgres endpoint.

---

## 4. GitOps & ArgoCD Sync Issues

### Issue: Application in `OutOfSync` or `Degraded` state
*   **Likely Cause:** Manual cluster modifications created configuration drift, or Git repository webhook failed.
*   **Resolution:**
    1.  Identify conflicting resources in ArgoCD:
        ```bash
        argocd app diff fraud-detection-service --server argocd-server.argocd.svc
        ```
    2.  Sync the state programmatically, forcing prune to delete unmanaged manual configurations:
        ```bash
        argocd app sync fraud-detection-service --prune
        ```

---

## 5. Terraform Operational Issues

### Issue: `Error: Resource Already Exists` during apply
*   **Likely Cause:** State file got out of sync with actual AWS assets.
*   **Resolution:**
    1.  Import the existing asset:
        ```bash
        terraform import <terraform-resource-identifier> <actual-aws-arn-or-id>
        ```

### Issue: Terraform State is Locked
*   **Likely Cause:** Previous terraform execution was interrupted, leaving a lock in DynamoDB.
*   **Resolution:**
    1.  Retrieve lock ID from console error.
    2.  Unlock the state:
        ```bash
        terraform force-unlock <LOCK_ID>
        ```
