# Deployment Guide

This guide explains how to deploy the Match Predictor API to Google Cloud Run.

## Prerequisites

- Google Cloud Project with billing enabled
- `gcloud` CLI installed and configured
- Docker installed locally (for testing)
- Repository pushed to GitHub

## Quick Start - Cloud Run Deployment

### 1. Prepare Your Google Cloud Project

```bash
# Set your project ID
export PROJECT_ID="your-project-id"
gcloud config set project $PROJECT_ID

# Enable required APIs
gcloud services enable \
  cloudbuild.googleapis.com \
  run.googleapis.com \
  containerregistry.googleapis.com
```

### 2. Set Up Secrets in Google Cloud Secret Manager

Store your API keys securely:

```bash
# Store Gemini API Key
echo -n "YOUR_GEMINI_API_KEY" | gcloud secrets create GEMINI_API_KEY --data-file=-

# Store Football Data API Key
echo -n "YOUR_FOOTBALL_DATA_KEY" | gcloud secrets create FOOTBALL_DATA_KEY --data-file=-

# Grant Cloud Run service access to secrets
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format='value(projectNumber)')
gcloud secrets add-iam-policy-binding GEMINI_API_KEY \
  --member=serviceAccount:$PROJECT_NUMBER-compute@developer.gserviceaccount.com \
  --role=roles/secretmanager.secretAccessor

gcloud secrets add-iam-policy-binding FOOTBALL_DATA_KEY \
  --member=serviceAccount:$PROJECT_NUMBER-compute@developer.gserviceaccount.com \
  --role=roles/secretmanager.secretAccessor
```

### 3. Deploy to Cloud Run

#### Option A: Simple One-Line Deploy (Recommended for First-Time)

```bash
gcloud run deploy match-predictor \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 512Mi \
  --cpu 1 \
  --timeout 3600s \
  --set-env-vars PORT=8080 \
  --update-secrets GEMINI_API_KEY=GEMINI_API_KEY:latest,FOOTBALL_DATA_KEY=FOOTBALL_DATA_KEY:latest
```

#### Option B: Using Cloud Build (CI/CD)

```bash
# Push changes to GitHub
git add .
git commit -m "Setup deployment files"
git push

# Connect your repository and enable Cloud Build
gcloud builds submit \
  --config cloudbuild.yaml \
  --substitutions=_GEMINI_API_KEY="$(gcloud secrets versions access latest --secret=GEMINI_API_KEY)",_FOOTBALL_DATA_KEY="$(gcloud secrets versions access latest --secret=FOOTBALL_DATA_KEY)"
```

### 4. Test Your Deployment

```bash
# Get the service URL
SERVICE_URL=$(gcloud run services describe match-predictor \
  --region us-central1 \
  --format 'value(status.url)')

# Health check
curl $SERVICE_URL/health

# Make a prediction
curl -X POST $SERVICE_URL/predict \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Predict the outcome of an upcoming Premier League match between Arsenal and Chelsea."}'

# View interactive API docs
# Open: $SERVICE_URL/docs
```

## Local Testing

Test the Docker image locally before deploying:

```bash
# Build the image
docker build -t match-predictor:latest .

# Run with local .env file
docker run -p 8080:8080 \
  --env-file .env \
  match-predictor:latest

# Test the API
curl http://localhost:8080/health
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Predict Manchester City vs Liverpool"}'
```

## API Endpoints

### Health Check
```
GET /health
```
Returns: `{"status": "healthy"}`

### API Documentation
```
GET /docs
```
Interactive Swagger UI documentation

### Make a Prediction
```
POST /predict
Content-Type: application/json

{
  "prompt": "Predict the outcome of [match description]"
}
```

Response:
```json
{
  "prediction": "[Agent prediction text with form analysis, tactical factors, probabilities, and predicted scoreline]"
}
```

## Monitoring and Logs

```bash
# View recent logs
gcloud run services describe match-predictor --region us-central1

# Stream logs in real-time
gcloud run services logs read match-predictor --region us-central1 --limit 50 --follow

# View metrics in Cloud Console
# https://console.cloud.google.com/run/detail/us-central1/match-predictor/metrics
```

## Cost Optimization

- **Memory**: Start with 512Mi (current config), increase if needed
- **CPU**: 1 CPU is sufficient for initial version
- **Timeout**: Set to 3600s (1 hour) to allow for API calls
- **Autoscaling**: Cloud Run auto-scales from 0 to your max instances

## Environment Variables

Set these in Cloud Run environment configuration:

- `PORT` - Server port (default: 8080)
- `GEMINI_API_KEY` - Your Gemini API key (use Secret Manager)
- `FOOTBALL_DATA_KEY` - Your football-data.org API key (use Secret Manager)

## Troubleshooting

### 404 Model Not Found
If you get a 404 error for Gemini model:
- Check your GEMINI_API_KEY is valid
- Verify the model name in `agent.py` (currently using `gemini-3.6-flash`)

### API Key Errors
```bash
# Re-update secrets if changed
gcloud secrets versions add GEMINI_API_KEY --data-file=- < <(echo -n "new_key")
```

### Deployment Fails
```bash
# Check build logs
gcloud builds log [BUILD_ID] --limit=100

# Check deployment status
gcloud run services describe match-predictor --region us-central1
```

## Scaling for Production

For production improvements:

1. **Increase Memory/CPU**:
   ```bash
   gcloud run services update match-predictor \
     --memory 2Gi \
     --cpu 2 \
     --region us-central1
   ```

2. **Set Min Instances** (to avoid cold starts):
   ```bash
   gcloud run services update match-predictor \
     --min-instances 1 \
     --region us-central1
   ```

3. **Add Rate Limiting**: Update `app.py` with rate limiting middleware

4. **Add Caching**: Cache prediction results for identical prompts

5. **Error Tracking**: Integrate Google Cloud Error Reporting

6. **Custom Domain**: Connect a custom domain to your Cloud Run service

## CI/CD Pipeline

The `cloudbuild.yaml` file enables automatic deployment on every push to main. To activate:

1. Connect your GitHub repo to Cloud Build
2. Create a build trigger for the main branch
3. On each push, changes are automatically built and deployed

## Next Steps

After initial deployment:
- [ ] Monitor error logs and performance
- [ ] Improve prediction accuracy based on real usage
- [ ] Add caching for repeated queries
- [ ] Implement rate limiting
- [ ] Add authentication for production
- [ ] Set up continuous monitoring and alerting
- [ ] Performance testing and optimization
