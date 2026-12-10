# ticket-api-azure

A simple ticket API built with FastAPI, deployed to **Azure Container Apps** with a fully automated **CI/CD pipeline** (GitHub Actions) and **infrastructure as code** (Terraform).

**Live demo:** `https://ca-ticket-api.kindocean-6cc19357.francecentral.azurecontainerapps.io` – the first request may take ~15 s (the app scales to zero when idle).

## Architecture

```mermaid
flowchart LR
    dev[Developer] -->|git push| gh[GitHub repo]
    gh --> test[GitHub Actions: tests]
    test -->|main only| deploy[GitHub Actions: deploy]
    deploy -->|OIDC login| entra[Microsoft Entra ID]
    deploy -->|docker push :commit-sha| acr[Azure Container Registry]
    deploy -->|az containerapp update| app[Azure Container App]
    acr -->|pull via managed identity| app
    user[User] -->|HTTPS| app
    tf[Terraform] -.->|provisions| acr
    tf -.->|provisions| app
```

## Tech stack

- **App:** Python 3.12, FastAPI, pytest
- **Containers:** Docker
- **CI/CD:** GitHub Actions
- **Infrastructure as Code:** Terraform (azurerm provider)
- **Azure:** Container Apps, Container Registry, Managed Identity, RBAC, workload identity federation (OIDC)

## CI/CD pipeline

On every push:

1. **test** – install dependencies, run `pytest`, check that the Docker image builds.
2. **deploy** – only on `main` and only if tests pass:
   log in to Azure with OIDC → build the image tagged with the commit SHA → push to ACR → update the Container App.

## API endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Health check |
| POST | `/tickets?title=...` | Create a ticket |
| GET | `/tickets` | List tickets |

Interactive docs: `/docs`

## Key decisions

- **Least-privilege access** – the app pulls images using a managed identity
  with the `AcrPull` role scoped to the registry only. No need for passwords anywhere.
- **Passwordless CI/CD (OIDC)** – GitHub Actions authenticates to Azure via
  federated credentials (immutable subject), so there are no secrets to store or rotate.
- **Immutable image tags** – every image is tagged with the commit SHA instead
  of `latest`, so each deployment is traceable and creates a new revision.
- **Gated deployments** – deploy runs only after passing all the tests and only on `main`.
- **Clear ownership** – Terraform manages infrastructure; the pipeline manages
  the running image version (`ignore_changes` prevents Terraform from
  rolling back deployments).
- **Terraform over Bicep** – one tool for any provider, not just Azure.
- **Azure Container Apps** – serverless with scale-to-zero, near-zero cost at
  low traffic (runs only when needed), no servers to maintain.

## Known limitations

- Tickets are stored in memory, so data is lost on restart or redeploy
  (next step: external database).
- Terraform state is stored locally (next step: remote state in Azure Storage).

## Run locally

```bash
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt   # Windows
.venv\Scripts\python -m uvicorn app.main:app --reload
.venv\Scripts\python -m pytest -v
```

With Docker:

```bash
docker build -t ticket-api .
docker run -p 8000:8000 ticket-api
```

Then open http://localhost:8000/docs

## Deploy the infrastructure

```bash
cd infra
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

Requirements: Azure CLI (`az login`), Terraform, and these resource providers registered on the subscription:
`Microsoft.ContainerRegistry`, `Microsoft.App`, `Microsoft.OperationalInsights`, `Microsoft.ManagedIdentity`.

GitHub repository secrets used by the pipeline: `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`.

## Project structure

```
ticket-api-azure/
├── app/main.py                  # FastAPI application
├── tests/test_main.py           # pytest tests
├── infra/main.tf                # Terraform: all Azure resources
├── .github/workflows/ci.yml     # CI/CD pipeline
├── Dockerfile
└── requirements.txt
```