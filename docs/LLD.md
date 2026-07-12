# Low-Level Design (LLD)

## 1. API Specifications & Data Structures

The FastAPI serving microservice implements the following REST endpoints:

### POST /predict
Processes transaction information and determines fraud likelihood.

*   **Request Schema (JSON):**
    ```json
    {
      "transaction_amount": 1250.00,
      "hour_of_day": 3,
      "user_age": 42,
      "transaction_velocity": 8.5
    }
    ```
*   **Response Schema (JSON):**
    ```json
    {
      "fraud_probability": 0.892,
      "is_fraud": 1
    }
    ```

### GET /health
Used for Kubernetes liveness and readiness probes.
*   **Response:** `{"status": "healthy", "model_loaded": true}`

### GET /metrics
Exposes raw Prometheus metrics scraped by the Prometheus daemon.

---

## 2. Infrastructure Design (Terraform Specifications)

*   **AWS VPC:** CIDR `10.0.0.0/16`. Subnet distribution:
    *   `public-0`: `10.0.1.0/24` (AZ-a)
    *   `public-1`: `10.0.2.0/24` (AZ-b)
    *   `private-0`: `10.0.10.0/24` (AZ-a)
    *   `private-1`: `10.0.11.0/24` (AZ-b)
*   **PostgreSQL RDS:** Sized on `db.t3.medium` running Postgres version 15.
*   **Managed Node Group:** Consists of `t3.xlarge` instances with autoscaling configured between 2 and 5 nodes.

---

## 3. Kubernetes Specifications & RBAC

*   **Namespaces:**
    *   `mlops`: Hosts Airflow, MLflow, and Postgres StatefulSet.
    *   `monitoring`: Hosts Prometheus, Grafana, and Loki.
    *   `kserve-serving`: Hosts prediction deployments.
    *   `argocd`: Hosts GitOps engines.
*   **RBAC Setup:** Prometheus uses a dedicated `ClusterRole` and `ClusterRoleBinding` permitting read-only access to nodes, pods, services, and endpoints metrics.

---

## 4. Machine Learning & Orchestration Flow

```mermaid
sequenceDiagram
    autonumber
    participant Airflow as Airflow Scheduler
    participant DVC as DVC Pipeline
    participant Train as train.py
    participant MLflow as MLflow Server
    participant Promo as promote_model.py

    Airflow->>DVC: Triggers DVC pipeline stages
    DVC->>Train: Executes model fit commands
    Train->>MLflow: Logs params, metrics, and saves model binary
    Airflow->>Promo: Runs promotion check
    Promo->>MLflow: Fetches Staging version
    Promo->>MLflow: Promotes Staging model -> Production
```
---

## 5. CI/CD & GitOps Integration

1.  **CI Pipeline:**
    *   Triggered on commits to the repository.
    *   Runs `flake8` for linting.
    *   Runs `pytest` tests using fastapi test client.
    *   Compiles Docker container and runs Trivy scan.
    *   Pushes container to ECR tagged with the Git SHA.
2.  **GitOps Sync Pipeline:**
    *   The workflow updates image tags in `kubernetes/kserve/kserve-setup.yaml`.
    *   ArgoCD detects the commit, initiates auto-sync, and applies the updated manifest to EKS.
