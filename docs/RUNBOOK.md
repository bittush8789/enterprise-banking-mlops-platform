# Operational Runbook

## 1. Daily Operations & Maintenance Tasks

### A. Monitoring Postgres Database Health
The PostgreSQL metadata store (RDS or Kubernetes StatefulSet) requires periodic review:
*   To check local Postgres pod logs:
    ```bash
    kubectl logs -n mlops StatefulSet/postgres
    ```
*   To backup Postgres schema definitions:
    ```bash
    kubectl exec -it postgres-0 -n mlops -- pg_dump -U mlopsadmin mlopsdb > backup.sql
    ```

### B. Checking Airflow DAG Execution Status
Verify Airflow pipelines daily:
*   Access the Webserver UI at `http://airflow.banking-mlops.internal`.
*   Ensure the `enterprise_banking_mlops_pipeline` is toggled `Active`.
*   Verify that tasks like `drift_analysis` run daily without timeout failures.

---

## 2. Incident Response Playbook

### Incident: High Inference Latency (`ModelAPIHighLatency` alert triggered)
1.  **Check Pod Status:**
    Identify if prediction pods are restart looping or resource constrained:
    ```bash
    kubectl get pods -n kserve-serving
    ```
2.  **Inspect Resource Usage:**
    Check CPU and Memory limits consumption:
    ```bash
    kubectl top pods -n kserve-serving
    ```
3.  **Inspect logs:**
    Stream FastAPI server logs to identify slow SQL queries or load issues:
    ```bash
    kubectl logs -n kserve-serving -l app=fraud-detector --tail=100
    ```

### Incident: Evidently AI Data Drift Detected (`DataDriftAlert` triggered)
1.  Verify the drift metric value in Prometheus dashboard or by examining `drift-detection/evidently/drift_score.txt`.
2.  Inspect `drift_report.html` for feature breakdown.
3.  Ensure that the Airflow branch transitioned to `trigger_retraining`.
4.  Once retraining completes, check that `promote_model.py` runs to promote the new model version to Production in MLflow Registry.

---

## 3. Dynamic Scaling Operations

### A. Manual Node Scaling (Emergency Capacity Increase)
To manually scale EKS worker nodes if automatic autoscaling is lagging:
```bash
aws eks update-nodegroup-config \
  --cluster-name banking-mlops-cluster \
  --nodegroup-name production-node-group \
  --scaling-config minSize=3,maxSize=8,desiredSize=5
```

### B. Adjusting KServe Pod Limits
Modify deployment constraints inside `kubernetes/kserve/kserve-setup.yaml`:
*   Increase `maxReplicas` to `10`.
*   Adjust `target` concurrency parameter (e.g. from `10` to `5` to force aggressive scaling).
