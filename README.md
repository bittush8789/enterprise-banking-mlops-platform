# Enterprise Banking MLOps Platform

[![MLOps Pipeline](https://img.shields.io/badge/Pipeline-Active-brightgreen.svg)](#)
[![AWS Infrastructure](https://img.shields.io/badge/AWS-EKS-orange.svg)](#)
[![GitOps Powered](https://img.shields.io/badge/GitOps-ArgoCD-blue.svg)](#)

A production-grade, highly resilient, and regulatory-compliant machine learning operations platform designed to detect fraudulent credit card transactions in real-time. Built specifically for financial institutions dealing with high-throughput transaction flows and evolving fraud strategies.

---

## 1. Project Overview & Business Problem

Banks handle billions of digital payment transactions daily. Financial fraud costs the global banking sector tens of billions of dollars annually. To counter this, banks deploy real-time Machine Learning (ML) inference models. 

However, customer transactional behaviors, merchant types, and malicious techniques change constantly over time. This leads to **Data Drift** and **Concept Drift**, causing deployed models to decay rapidly. The consequences of slow or unmanaged ML cycles in banks include:
*   **Direct Financial Losses:** Higher rates of undetected fraudulent transactions.
*   **Poor Customer Experience:** Elevated false positives causing valid transactions to be blocked.
*   **Regulatory Penalties:** Lack of transparency, model governance, audit trails, and strict data compliance violations (e.g., GDPR, CCPA, PCI-DSS).
*   **Operational Friction:** Slow, manual, and error-prone model deployment processes.

### The Solution
The **Enterprise Banking MLOps Platform** automates the entire machine learning lifecycle to enforce high availability, security, continuous model evaluation, and automated zero-downtime rollouts.

---

## 2. Platform End-to-End Architecture

The platform architecture bridges cloud-native infrastructure with data science workflows:

```mermaid
graph LR
    subgraph Infrastructure
      VPC[VPC Private Subnets] --> EKS[AWS EKS Cluster]
      RDS[(PostgreSQL RDS)]
      S3[Amazon S3 Bucket]
    end

    subgraph CI/CD & GitOps
      GH[GitHub Repository] -->|Triggers| GA[GitHub Actions]
      GA -->|Pushes Image| ECR[Amazon ECR]
      GA -->|Commits Tags| GH
      Argo[ArgoCD] -->|Pulls Manifests| GH
      Argo -->|Syncs state| EKS
    end

    subgraph Serving & Observability
      KServe[KServe Predictor] -->|Exposes API| Ingress[Nginx Ingress]
      Prom[Prometheus] -->|Scrapes Metrics| KServe
      Grafana[Grafana Dashboards] -->|Visualizes| Prom
      Loki[Loki Engine] -->|Aggregates Logs| EKS
    end
```

---

## 3. Directory Layout

The repository is structured logically to separate platform concerns:

```text
enterprise-banking-mlops-platform/
├── infrastructure/               # Infrastructure as Code (IaC) layer
│   └── terraform/                # AWS VPC, EKS, RDS, S3 configurations
├── kubernetes/                   # Core application deployment manifests
│   ├── namespaces/               # Namespaces (mlops, monitoring, etc.)
│   ├── storage/                  # GP3 StorageClass configuration
│   ├── postgres/                 # Metadata backup database configs
│   ├── mlflow/                   # MLflow deployments and ingress
│   ├── airflow/                  # Airflow deployments, PVC, and ingress
│   ├── kserve/                   # InferenceService & Canary configs
│   ├── prometheus/               # Prometheus cluster scraper rules
│   ├── grafana/                  # Grafana server and dashboards mount
│   ├── loki/                     # Loki database deployment
│   └── argocd/                   # ArgoCD base installer files
├── applications/                 # Machine Learning services
│   └── fraud-detection/          
│       ├── training/             # Data loading and training scripts
│       ├── inference/            # FastAPI predictors and endpoints
│       ├── tests/                # Unit and integration pytest modules
│       ├── Dockerfile            # Multi-stage python image docker spec
│       └── requirements.txt      # Application library dependencies
├── airflow/                      # Data pipeline orchestration
│   └── dags/                     # Directed Acyclic Graphs (DAGs)
├── dvc/                          # Data Version Control parameters
│   └── config                    # Remote storage connections
├── mlflow/                       # Model tracking and promotion
│   └── registry/                 # MLflow API models promotion script
├── github-actions/               # CI/CD Workflows
│   └── workflows/                # GitHub Actions pipeline definition
├── argocd/                       # GitOps setups
│   ├── projects/                 # ArgoCD AppProject permissions
│   ├── applications/             # KServe application sync spec
│   └── app-of-apps/              # App-of-apps pattern root manifest
├── monitoring/                   # Observability parameters
│   ├── prometheus/               # Custom prometheus alerts
│   ├── grafana/                  # Provisioning configuration
│   └── loki/                     # Promtail configurations
└── drift-detection/              # Drift reporting and validation
    └── evidently/                # Evidently AI calculation engine
```

---

## 4. Key Platform Features

*   **Infrastructure as Code (IaC):** Modular, scalable Terraform configurations to provision VPCs, EKS node groups, ECR, S3, and RDS PostgreSQL databases.
*   **Kubernetes-Native Model Serving (KServe):** Serverless architecture with scaling-to-zero capabilities, canary deployments (e.g., 90/10 split traffic), and low-latency prediction routing.
*   **GitOps Orchestration (ArgoCD):** Strict Git-based environment synchronization ensuring declarative state enforcement.
*   **Automated Continuous Retraining:** Apache Airflow schedules daily drift analysis using **Evidently AI**. If drift exceeds defined metrics thresholds, Airflow automatically executes retraining pipelines, saves new artifacts to the **MLflow Model Registry**, and triggers deployment update loops.
*   **CI/CD Pipeline (GitHub Actions):** Automates linting, test suite executions, Docker security vulnerability scanning with **Trivy**, pushing clean containers to ECR, and committing image tags back to git.
*   **Full observability stack:** Centralized logs with Loki/Promtail, resource/model metrics scraping with Prometheus, and visualization dashboards in Grafana.

---

## 5. Quick Start Instructions

For extensive guides, consult the files inside the `docs/` directory:
*   [HLD.md](file:///d:/Ai%20infra%20&%20ai%20plateform/Enterprise%20Banking%20MLOps%20Platform/docs/HLD.md) — High-Level Design document.
*   [LLD.md](file:///d:/Ai%20infra%20&%20ai%20plateform/Enterprise%20Banking%20MLOps%20Platform/docs/LLD.md) — Low-Level Design document.
*   [INSTALLATION.md](file:///d:/Ai%20infra%20&%20ai%20plateform/Enterprise%20Banking%20MLOps%20Platform/docs/INSTALLATION.md) — Step-by-step setup guides.
*   [DEPLOYMENT_GUIDE.md](file:///d:/Ai%20infra%20&%20ai%20plateform/Enterprise%20Banking%20MLOps%20Platform/docs/DEPLOYMENT_GUIDE.md) — Code deployment and rollback policies.
*   [RUNBOOK.md](file:///d:/Ai%20infra%20&%20ai%20plateform/Enterprise%20Banking%20MLOps%20Platform/docs/RUNBOOK.md) — Daily administration operations.
*   [TROUBLESHOOTING.md](file:///d:/Ai%20infra%20&%20ai%20plateform/Enterprise%20Banking%20MLOps%20Platform/docs/TROUBLESHOOTING.md) — Pod error codes, MLflow failures, and EKS debugging guides.
*   [SECURITY.md](file:///d:/Ai%20infra%20&%20ai%20plateform/Enterprise%20Banking%20MLOps%20Platform/docs/SECURITY.md) — IAM permissions, RBAC, and network security.
*   [OBSERVABILITY.md](file:///d:/Ai%20infra%20&%20ai%20plateform/Enterprise%20Banking%20MLOps%20Platform/docs/OBSERVABILITY.md) — Alerts, metrics, and log profiles.
*   [COST_OPTIMIZATION.md](file:///d:/Ai%20infra%20&%20ai%20plateform/Enterprise%20Banking%20MLOps%20Platform/docs/COST_OPTIMIZATION.md) — Spot instances and pricing management guidelines.

---

## 6. License & Support

This platform is configured for enterprise integration within Banking infrastructures. For access rights, contact the internal Enterprise Architecture Council.
