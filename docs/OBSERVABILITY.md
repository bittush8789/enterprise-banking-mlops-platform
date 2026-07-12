# Observability Framework

## 1. Metrics & Instrumentation

The platform instruments both infrastructure resources and machine learning quality metrics:

### A. Infrastructure Metrics (Scraped via Prometheus)
*   `container_cpu_usage_seconds_total`: Triggers alerts if pods exceed 85% cpu utilization limits.
*   `container_memory_working_set_bytes`: Monitors serving containers for Out-Of-Memory (OOM) killer risks.
*   `kube_pod_status_phase`: Tracks number of pods in `Failed` or `Pending` status.

### B. Model Performance Metrics (Exposed at `/metrics` by FastAPI)
*   `predictions_total{status="success"}`: Counter incremented for every successfully calculated inference.
*   `predictions_total{status="exception"}`: Tracks runtime pipeline errors.
*   `request_latency_seconds_bucket`: Histogram measuring prediction response speed (P95/P99 targets: <200ms).

### C. Drift Metrics (Evidently AI integration)
*   `evidently_drift_score`: Numerical value representing the percentage of drifted features in input transactions.

---

## 2. Centralized Logging (Loki & Promtail)

Log files from all EKS namespaces are streamed by Promtail to a Loki cluster:
*   To search error traces in the FastAPI serving pod using LogQL:
    ```text
    {namespace="kserve-serving", container="fraud-detector"} |= "exception"
    ```
*   To search Postgres authentication errors:
    ```text
    {namespace="mlops", container="postgres"} |= "FATAL"
    ```

---

## 3. Grafana Dashboards Structure

Grafana mounts a unified dashboard showing:
1.  **System Latency Panel:** Real-time request response speeds (P99, P95, P50).
2.  **Inference Throughput Panel:** Queries per second (QPS) classified by status code.
3.  **Data Drift Gauge:** Numerical Evidently AI metrics. If the gauge transitions from Green (0-0.3) to Yellow (0.3-0.5) or Red (>0.5), it indicates data drift.
4.  **Resource Panels:** Memory and CPU footprints of KServe containers.

---

## 4. Alert Routing Strategy

When alert thresholds are crossed, Prometheus Alertmanager processes the notification:
*   **Critical Alerts (e.g. `ModelServingErrorRateHigh`):** Routed immediately to PagerDuty or Opsgenie to page the on-call engineer.
*   **Warning Alerts (e.g. `DataDriftAlert`):** Dispatched via webhook to Slack channels (`#mlops-alerts`) and triggers the Airflow scheduler endpoint to initiate the retraining run.
