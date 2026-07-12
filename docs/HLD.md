# High-Level Design (HLD)

## 1. Business Use Case & Context
In retail and investment banking, seconds determine whether a transaction is authenticated or intercepted as fraud.
The **Enterprise Banking MLOps Platform** manages the lifecycle of classification models designed to scan transaction characteristics (amount, velocity, age, hour) and tag fraudulent patterns. The HLD ensures this workload is distributed across auto-scaling clusters, monitored continuously for drift, and redeployed automatically.

---

## 2. Component Design & Architecture

```mermaid
graph TD
    subgraph Client Application
      API[Mobile / Online Banking App]
    end

    subgraph Serving Plane (KServe)
      IG[Ingress Gateway] --> IS[Inference Service]
      IS --> v1[Fraud Model v1 - 90%]
      IS --> v2[Fraud Model v2 - 10%]
    end

    subgraph Data & Pipeline Orchestration
      AF[Apache Airflow] --> DVC[DVC Engine]
      AF --> EV[Evidently AI Drift Scraper]
      AF --> TR[Scikit-Learn Train Script]
    end

    subgraph Metadata & Storage
      RDS[(RDS PostgreSQL)]
      S3[Amazon S3 Bucket]
      MLF[MLflow Tracking Server]
    end

    API -->|REST POST /predict| IG
    v1 -->|Log Request| EV
    EV -->|Drift Report| S3
    TR -->|Write Runs| MLF
    MLF -->|Store Schema| RDS
    MLF -->|Store Artifacts| S3
```

---

## 3. Data Flow Diagram

1.  **Prediction Request Path:**
    *   Client application triggers POST request to `/predict` at Ingress.
    *   Ingress routes the load to KServe InferenceService.
    *   KServe applies traffic weights (90% to Baseline, 10% to Canary).
    *   The model returns response schema containing `fraud_probability` and `is_fraud`.
    *   Metrics counters (`predictions_total`, latency histograms) register values for Prometheus.

2.  **Continuous Retraining Path:**
    *   Airflow triggers daily DAG.
    *   **Data Validation** compares input transactions schema.
    *   **Drift Analysis** uses Evidently AI to run tests against reference data.
    *   If drift > 0.5, the DAG branches to **Trigger Retraining**.
    *   Retraining script fits a new RandomForest model, registers it in MLflow, and saves the binary.
    *   **Model Promotion** transitions state to Production.
    *   ArgoCD detects git reference tag change and synchronizes state, rolling out the new predictor.

---

## 4. Deployment Architecture & Cluster Topology
The deployment resides in Amazon EKS spread across 3 Availability Zones (AZs) inside a custom VPC:
*   **Public Subnets:** Contain NAT Gateways and Ingress controllers.
*   **Private Subnets:** Host EKS managed node groups (t3.xlarge nodes) and PostgreSQL RDS instance.
*   **External Integrations:** GitHub Actions builds, tests, and pushes images using IAM Role assumptions (OIDC provider).

---

## 5. Scaling Strategy
*   **Pod Autoscaling:** Managed by Knative Pod Autoscaler (KPA) inside KServe, scaling based on incoming request concurrency thresholds. Scale-to-zero is configured to reduce costs during off-peak windows.
*   **Cluster Autoscaling:** Enabled using Kubernetes Cluster Autoscaler, which provisions new instances in the node group when pending pods exceed resources capacity.
*   **Database Scaling:** Sized with RDS storage autoscaling enabled, growing from 20GB up to 100GB automatically.
