# Azure AKS Observability POC

A proof-of-concept demonstrating production-grade DevOps engineering on Azure Kubernetes Service (AKS) with full-stack observability, GitHub Actions CI/CD automation, and Azure managed services integration.

## What This POC Demonstrates

This project mirrors the tech stack required by the Adria Solutions DevOps Engineer role:

- **AKS Kubernetes Operations** — Deployment manifests, HPA, namespace management, health probes
- **GitHub Actions CI/CD** — Reusable workflows for build, test, and deploy automation
- **Prometheus + Grafana + Alertmanager** — Full observability stack with custom alert rules
- **Azure Key Vault Integration** — Secret injection via CSI driver and environment variables
- **Azure PostgreSQL Flexible Server** — Schema management and connection pooling simulation
- **Redis Cache** — Session caching pattern with TTL management
- **Azure Monitor Alerts** — Infrastructure-level alerting configuration
- **Terraform IaC** — Azure resource provisioning (AKS, Key Vault, PostgreSQL, Redis)

## Repository Structure

```
azure-aks-observability-poc/
├── .github/
│   └── workflows/
│       ├── ci.yml                    # Build and test pipeline
│       ├── deploy-aks.yml            # AKS deployment workflow
│       └── observability-check.yml  # Prometheus/Grafana health check
├── terraform/
│   ├── main.tf                       # AKS cluster + Azure services
│   ├── variables.tf
│   ├── outputs.tf
│   └── modules/
│       ├── aks/
│       ├── keyvault/
│       ├── postgresql/
│       └── redis/
├── k8s/
│   ├── namespace.yaml
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── hpa.yaml
│   ├── configmap.yaml
│   └── secret-provider.yaml          # Key Vault CSI driver
├── observability/
│   ├── prometheus/
│   │   ├── prometheus.yaml
│   │   └── alert-rules.yaml
│   ├── grafana/
│   │   └── dashboard.json
│   └── alertmanager/
│       └── alertmanager.yaml
├── app/
│   ├── main.py                       # Sample FastAPI app
│   ├── redis_client.py               # Redis cache helper
│   ├── db.py                         # PostgreSQL connection helper
│   └── requirements.txt
├── tests/
│   ├── test_aks_manifests.py
│   ├── test_terraform_modules.py
│   ├── test_github_actions_workflows.py
│   ├── test_observability_config.py
│   ├── test_redis_client.py
│   ├── test_db_helpers.py
│   └── test_keyvault_integration.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Prerequisites

- Azure CLI (`az`) authenticated to an Azure subscription
- `kubectl` configured for AKS cluster
- Terraform >= 1.5.0
- Python >= 3.11
- GitHub Actions configured with Azure service principal secrets

## Quick Start

### 1. Provision Azure Infrastructure

```bash
cd terraform
terraform init
terraform plan -var="environment=dev"
terraform apply -var="environment=dev"
```

### 2. Connect to AKS

```bash
az aks get-credentials --resource-group rg-aks-observability-poc --name aks-observability-poc
kubectl get nodes
```

### 3. Deploy Application

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/
kubectl get pods -n observability-poc
```

### 4. Deploy Observability Stack

```bash
# Deploy Prometheus + Alertmanager
kubectl apply -f observability/prometheus/
# Deploy Grafana
kubectl apply -f observability/grafana/
```

### 5. Run Tests

```bash
pip install -r requirements.txt
pytest tests/ -v --tb=short
```

## GitHub Actions Workflows

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `ci.yml` | Push / PR | Lint, test, build Docker image |
| `deploy-aks.yml` | Tag push | Deploy to AKS via kubectl |
| `observability-check.yml` | Schedule (hourly) | Verify Prometheus targets are up |

## Key Design Patterns

### Azure Key Vault Secret Injection

Secrets (PostgreSQL password, Redis connection string) are stored in Azure Key Vault and injected into pods via the Azure Key Vault Provider for Secrets Store CSI Driver — no plaintext secrets in Kubernetes manifests.

### Prometheus Alert Rules

Custom alert rules fire on:
- Pod restart rate > 3 in 5 minutes
- AKS node CPU > 80% for 10 minutes
- PostgreSQL connection count > 90% of max
- Redis memory usage > 75%

### Horizontal Pod Autoscaling

The application deployment is configured with HPA targeting 70% CPU utilisation, scaling between 2 and 10 replicas — demonstrating production-grade Kubernetes resource management.

## Technologies Used

| Category | Tools |
|----------|-------|
| Cloud | Microsoft Azure (AKS, Key Vault, PostgreSQL Flexible Server, Redis Cache, Azure Monitor) |
| CI/CD | GitHub Actions |
| Observability | Prometheus, Grafana, Alertmanager, Azure Monitor Alerts |
| IaC | Terraform |
| Containers | Docker, Kubernetes (AKS) |
| Languages | Python, HCL, YAML |

## Author

Mourya Padmanabhuni — [GitHub](https://github.com/mouryapt) | [LinkedIn](https://www.linkedin.com/in/mourya-padmanabhuni/)
