# Security & Compliance Architecture

## 1. AWS IAM & Identity Management

This platform enforces the Principle of Least Privilege across all resource interfaces:
*   **IAM OIDC Provider for EKS (IRSA):**
    We avoid using node-level instance profiles where possible. Instead, we register EKS ServiceAccounts with AWS IAM Roles using OpenID Connect (OIDC).
*   **ServiceAccount Role Binding (Example):**
    ```yaml
    apiVersion: v1
    kind: ServiceAccount
    metadata:
      name: mlflow-s3-sa
      namespace: mlops
      annotations:
        eks.amazonaws.com/role-arn: "arn:aws:iam::123456789012:role/production-mlops-s3-access"
    ```
    This grants S3-specific write credentials ONLY to the MLflow/Airflow container, blocking access from other workloads.

---

## 2. Kubernetes RBAC Matrix

Workloads are segregated across namespace boundaries using Kubernetes Role-Based Access Control (RBAC):
*   **argocd namespace:** Admin access to GitOps tools, restricted to cluster admins.
*   **monitoring namespace:** Read permissions to system metrics endpoints. Scrapers use dedicated `ClusterRole` permissions to access stats.
*   **kserve-serving namespace:** Predictor pods run under non-root user ID `10001` (configured in Dockerfile) to mitigate container escape risks.

---

## 3. Secret Management & Encryption

*   **Encryption-at-Rest:**
    *   **Amazon S3:** Default encryption enabled using AWS KMS Customer Managed Keys (CMKs).
    *   **PostgreSQL RDS:** Database volumes are encrypted using default `aws/rds` keys.
    *   **Kubernetes Secrets:** Secrets (like `postgres-secret`) are encrypted at the envelope layer using EKS KMS encryption providers.
*   **Secrets-in-Transit:**
    *   SSL/TLS enforced on all API queries. Ingress gateways handle TLS termination.
    *   PostgreSQL connections require `sslmode=require`.

---

## 4. Network Security & Segregation

The network configuration isolates critical databases from the public internet:
*   **Private Subnets:** EKS Worker nodes and Postgres RDS instances run entirely inside private subnets. Communication is only permitted via NAT gateways.
*   **Security Groups:**
    *   `eks-nodes-sg` allows traffic internally and accepts incoming requests exclusively from the EKS Control plane.
    *   `rds-sg` blocks all ingress traffic except requests coming on port `5432` from instances running within `eks-nodes-sg`.
*   **NetworkPolicies:** Enforce namespace-level isolation inside EKS, allowing traffic from the Nginx Ingress Controller to KServe serving pods while blocking ingress from non-mlops namespaces.
