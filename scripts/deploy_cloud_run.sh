#!/usr/bin/env bash
set -euo pipefail

SERVICE_NAME="voice-rag-api"
REGION="${REGION:-asia-south1}"
PROJECT_ID="$(gcloud config get-value project 2>/dev/null || true)"

if [[ -z "$PROJECT_ID" || "$PROJECT_ID" == "(unset)" ]]; then
  echo "No Google Cloud project selected. Run: gcloud config set project YOUR_PROJECT_ID"
  exit 1
fi

for secret in groq-api-key tavily-api-key; do
  if ! gcloud secrets describe "$secret" --project "$PROJECT_ID" >/dev/null 2>&1; then
    echo "Missing Secret Manager secret: $secret"
    echo "Create it first; do not put API keys in source control."
    exit 1
  fi
done

echo "Deploying $SERVICE_NAME to project $PROJECT_ID in $REGION"
gcloud run deploy "$SERVICE_NAME" \
  --source . \
  --project "$PROJECT_ID" \
  --region "$REGION" \
  --memory 4Gi \
  --cpu 2 \
  --timeout 300 \
  --concurrency 4 \
  --min 0 \
  --max 3 \
  --allow-unauthenticated \
  --set-secrets "GROQ_API_KEY=groq-api-key:latest,TAVILY_API_KEY=tavily-api-key:latest" \
  --set-env-vars "GROQ_MODEL=openai/gpt-oss-20b,STT_MODEL=whisper-large-v3-turbo,SIMILARITY_THRESHOLD=0.55,TOP_K=3,CACHE_TTL_SECONDS=60,REQUEST_TIMEOUT_SECONDS=20,MAX_AUDIO_BYTES=20971520"

SERVICE_URL="$(gcloud run services describe "$SERVICE_NAME" --project "$PROJECT_ID" --region "$REGION" --format='value(status.url)')"
echo
echo "Deployment command completed. Service URL: $SERVICE_URL"
echo "Health check: $SERVICE_URL/health"
