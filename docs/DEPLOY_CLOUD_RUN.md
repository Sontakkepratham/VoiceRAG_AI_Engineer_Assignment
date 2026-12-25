# Google Cloud Run deployment

This repository can deploy its FastAPI backend to Cloud Run in Mumbai (`asia-south1`). The Streamlit frontend remains on Streamlit Community Cloud.

## 1. Prerequisites

- A Google Cloud project with billing enabled.
- Google Cloud CLI installed and authenticated (`gcloud auth login`).
- APIs enabled: Cloud Run, Cloud Build, Artifact Registry and Secret Manager.
- Groq and Tavily API keys.

## 2. Create secrets (one time)

In Google Cloud Console → Security → Secret Manager, create two secrets:
- `groq-api-key`
- `tavily-api-key`

Add the corresponding API key as each secret's value. Do not commit credentials.

The identity used by the Cloud Run service must have Secret Manager Secret Accessor on these secrets. The deploying identity needs permission to deploy Cloud Run services and build source.

## 3. Select project and deploy

From the repository root in a terminal:

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com
bash scripts/deploy_cloud_run.sh
```

The script deploys the existing Dockerfile to `asia-south1` (Mumbai), configures 4 GiB memory, 2 vCPU, concurrency 4, zero minimum instances and a maximum of 3 instances. These are conservative initial settings, not a measured capacity guarantee. Review Cloud Run pricing and your billing budget before deployment.

The script expects Secret Manager secrets named exactly as above. If deployment fails because the Cloud Run runtime service account cannot access them, grant that service account `roles/secretmanager.secretAccessor` on both secrets and redeploy.

## 4. Verify backend

Open the service URL printed by the script and check `/health`. It should return:

```json
{"status":"ok"}
```

Then test the API docs at `/docs`. A healthy endpoint only proves the process is running; test a real query to validate model loading and provider credentials.

## 5. Connect Streamlit Community Cloud

In Streamlit Community Cloud → app → Settings → Secrets, set:

```toml
API_BASE_URL = "https://YOUR-CLOUD-RUN-URL"
```

Save and reboot the Streamlit app. Click **Check backend health** in its sidebar, then test a text query and an audio upload.

## Operational notes

- The service is public for the assignment demo (`--allow-unauthenticated`). Do not use this configuration for sensitive or production workloads without authentication, abuse controls and rate limits.
- Cloud Run can scale to zero. The first request after idle may be slow because the embedding model is loaded during startup.
- Model weights are downloaded during container startup and are not persisted across instance replacement. Startup time and memory must be checked after the first deployment.
- Current `/health` is a liveness check, not a provider/model readiness check.
- Cloud Run charges depend on actual CPU/memory time, requests, networking and free-tier eligibility. Set a budget alert in Google Cloud Billing.
