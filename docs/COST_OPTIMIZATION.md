# Cost Optimization Strategy

## 1. EKS Node Group Spot Instances

Using AWS Spot instances for worker nodes can reduce EC2 compute costs by up to 90% compared to On-Demand prices.

### Setup Spot Nodes for Non-Critical Workloads
Compute tasks (like daily Airflow DAG executions, model retraining, and DVC cache builders) are transient and fault-tolerant. We deploy these workloads onto a dedicated Spot Node Group:
*   Configure the Terraform node group capacity type to `SPOT`:
    ```hcl
    resource "aws_eks_node_group" "spot_nodes" {
      cluster_name    = aws_eks_cluster.main.name
      node_group_name = "spot-node-group"
      capacity_type   = "SPOT"
      instance_types  = ["t3.xlarge", "t3a.xlarge"]
      # scaling bounds...
    }
    ```
*   Kubernetes pods target these nodes using `tolerations` and `nodeAffinity` constraints.

---

## 2. Pod Resource Requests & Limits Sizing

Misconfigured container requests and limits lead to either "resource starvation" (causing pods to crash) or "over-provisioning" (leading to under-utilized EKS clusters).

We enforce strict resource limits in our manifests:
*   **FastAPI Predictor:**
    *   `requests`: CPU `500m`, Memory `1Gi`
    *   `limits`: CPU `1000m`, Memory `2Gi`
*   **KServe Model Server:**
    *   Scale-to-zero is enabled via Knative. If a model experiences no traffic for 15 minutes, Knative scale down its replica count to `0`. This eliminates computing costs during off-peak windows.

---

## 3. Storage Tiering & Lifecycle Management

Financial records and DVC cache data accumulate rapidly. We configure AWS S3 Lifecycle policies to optimize storage costs:

### A. MLflow Artifacts Bucket Policy
*   **Active Stage (0-90 Days):** Stored in **S3 Standard** class for fast access during model training and staging runs.
*   **Historical Stage (90-365 Days):** Moved to **S3 Standard-Infrequent Access (Standard-IA)**, reducing cost by 40%.
*   **Archived Stage (>365 Days):** Transitioned to **Amazon S3 Glacier Flexible Retrieval** for compliance audits, reducing cost by up to 80%.

### B. Auto-Cleanup of Transient Runs
Failed or unpromoted model runs in MLflow registry are purged after 30 days using S3 lifecycle rules matching the prefix `mlflow-artifacts/transient/`.
