# Deployment & Operations Guide

## 1. Infrastructure Release Procedure (IaC)

To update cloud assets (e.g. RDS instance sizes or EKS node groups limit size):
1.  Navigate to `infrastructure/terraform/`.
2.  Update values in `terraform.tfvars`.
3.  Perform a plan run to confirm no destructive resource replacement will happen unexpectedly:
    ```bash
    terraform plan -out=tfplan
    ```
4.  Apply changes:
    ```bash
    terraform apply tfplan
    ```

---

## 2. Application Deployment Pipeline

The application rollout process is fully automated via GitHub Actions:

```text
  [ Developer Push ] 
          |
          v
  [ Run Pytests ]
          |
          v
  [ Docker Build ] ---> [ Push to ECR ] ---> [ Update git tags ]
                                                    |
                                                    v
                                            [ ArgoCD Syncs EKS ]
```

---

## 3. ArgoCD GitOps Operations

ArgoCD synchronizes Kubernetes manifests declarative definitions with EKS cluster state:
*   To check synchronization status via CLI:
    ```bash
    argocd app get root-mlops-application --server argocd-server.argocd.svc
    ```
*   To force manual synchronization if self-healing is temporarily bypassed:
    ```bash
    argocd app sync root-mlops-application
    ```

---

## 4. Rollback Policy

In the event of anomalous behaviors (e.g. latency spikes or API validation failures) post-deployment, perform the following rollback operations:

### A. Immediate Code Rollback
Revert the git commit in the main branch to restore the previous stable build:
```bash
# Locate previous stable commit SHA
git log -n 5

# Revert to stable commit and push
git revert <COMMIT_SHA>
git push origin main
```
GitHub Actions will run tests, build the stable version, rewrite the container tags, and ArgoCD will automatically reconcile and roll back the pods.

### B. Immediate Manual Traffic Divert (KServe Emergency)
If the new Canary deployment is failing, set the canary split to 0 percent manually:
1.  Open `kubernetes/kserve/kserve-setup.yaml`.
2.  Change `canaryTrafficPercent` to `0`.
3.  Commit and push to trigger immediate ArgoCD reconciliation.
