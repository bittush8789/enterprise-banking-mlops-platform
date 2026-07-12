# Architecture Specification

## 1. End-to-End System Architecture

This system manages a closed-loop MLOps pipeline ensuring banking models are always accurate, audited, and secured.

```text
  [ Real-Time Client ] ------------> [ Ingress Controller ]
                                            |
                                            v
  [ Prometheus Scraper ] <----------- [ KServe Pods ] <====== [ S3 Storage (Model Binaries) ]
            |
            v
  [ Grafana Dashboard ]
            ^
            |
  [ Airflow Scheduler ] ----> [ Evidently AI ] ----> [ Retraining Script ] ----> [ MLflow Registry ]
```

---

## 2. Dynamic Workflow Sequences

### A. Real-Time Inference Request Flow
1.  A transaction occurs in the online payment gateway.
2.  Payment system invokes `POST /predict` on `https://fraud.banking-mlops.internal/predict`.
3.  Ingress Gateway routes the traffic to KServe.
4.  KServe serving pods process the input via the Scikit-Learn pipeline.
5.  Response containing prediction class (`is_fraud`) returns with sub-50ms latency.
6.  The transaction counts and latency timings are registered by the Prometheus client inside the container.

### B. Automated Training Flow
1.  Airflow executes the training task scheduler.
2.  Data is fetched, validated, and versioned using DVC commands.
3.  `train.py` runs and logs metrics (Accuracy, F1-Score) to MLflow tracking database (RDS Postgres).
4.  The model files are serialized and pushed to AWS S3.
5.  If evaluation metrics pass quality gates, the model is registered to MLflow Model Registry.

### C. Deployment Flow (GitOps)
1.  GitHub Actions updates the deployment manifest with ECR image details.
2.  Commit is saved to Git repository.
3.  ArgoCD polls Git, notices difference between EKS and repository, and triggers state synchronization.
4.  KServe applies rolling updates to serving pods.

### D. Monitoring & Drift Feedback Flow
1.  Evidently AI analyzes transaction logs and computes Kolmogorov-Smirnov metrics.
2.  Drift metrics are saved to Prometheus.
3.  If drift exceeds 0.50, Prometheus alerting system fires `ModelDataDriftDetected` alert.
4.  Airflow picks up the alert flag and runs the retraining pipeline.
