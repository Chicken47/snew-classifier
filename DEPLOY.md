# SNEW Classifier - RunPod Deployment Guide

Step-by-step guide to deploy the SNEW news classifier to RunPod Serverless using GitHub integration.

## Prerequisites

- GitHub account
- RunPod account (sign up at [runpod.io](https://www.runpod.io))
- This repository pushed to GitHub
- Credit card added to RunPod (for serverless billing)

## Step 1: Prepare GitHub Repository

### 1.1 Create GitHub Repository

1. Go to [GitHub](https://github.com/new)
2. Create a new repository (e.g., `snew-classifier`)
3. Make it public or private (both work)

### 1.2 Push Code to GitHub

```bash
cd snew_classifier_runpod

# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: SNEW classifier for RunPod"

# Add remote
git remote add origin https://github.com/YOUR_USERNAME/snew-classifier.git

# Push
git push -u origin main
```

## Step 2: Deploy to RunPod

### 2.1 Access RunPod Dashboard

1. Go to [RunPod Console](https://www.runpod.io/console)
2. Log in to your account
3. Navigate to **Serverless** → **Deploy**

### 2.2 GitHub Integration

1. Click the **"GitHub Repo"** button (bottom right of deploy page)
2. You'll be redirected to GitHub for authorization
3. Click **"Authorize RunPod"**
4. Select repositories to grant access (choose your repo or all repos)

### 2.3 Select Repository

1. Back in RunPod, you'll see a list of your repositories
2. Find and select `snew-classifier` (or whatever you named it)
3. Click **"Next"** or **"Continue"**

### 2.4 Configure Deployment

**Basic Settings:**
- **Name**: `snew-classifier` (or your preferred name)
- **GPU Type**: Select **RTX 4090** (recommended) or RTX 4080
- **Worker Configuration**:
  - Min Workers: `0` (scales to zero when idle)
  - Max Workers: `3` (adjust based on expected load)
  
**Advanced Settings (optional):**
- **Idle Timeout**: `300` seconds (5 minutes)
- **Execution Timeout**: `120` seconds

**Environment Variables:**
These are already set in `runpod.toml`, but you can override:
- `MODEL_ROOT`: `/models` (default)
- `BASE_MODEL`: `aryanator/bert_mlm_longnews` (default)
- `LORA_REPO`: `aryanator/bert_lora_snew_classifier` (default)
- `HF_TOKEN`: Only needed if your models are private

### 2.5 Deploy

1. Review your configuration
2. Click **"Deploy"**
3. Wait for the build process (~5-7 minutes)

The build process will:
- Clone your GitHub repo
- Build the Docker image from your Dockerfile
- Push to RunPod's container registry
- Start the serverless endpoint

## Step 3: Get Your Endpoint

### 3.1 Find Endpoint ID

Once deployment is complete:
1. You'll see your endpoint listed in the Serverless dashboard
2. Click on your endpoint name
3. Copy the **Endpoint ID** (looks like: `abc123xyz`)

### 3.2 Construct Endpoint URL

Your endpoint URL will be:
```
https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/runsync
```

For async requests:
```
https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/run
```

## Step 4: Test Your Endpoint

### 4.1 Quick Test with cURL

```bash
curl -X POST https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/runsync \
  -H "Content-Type: application/json" \
  -d '{
    "input": "Prime Minister announces new economic policy"
  }'
```

Expected response (after cold start ~30-60s):
```json
{
  "delayTime": 245,
  "executionTime": 45123,
  "id": "...",
  "output": {
    "predictions": [{
      "id": "...",
      "label": "Inform",
      "score": 0.8532
    }]
  },
  "status": "COMPLETED"
}
```

### 4.2 Test with Python Script

```bash
python test_endpoint.py https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/runsync
```

## Step 5: Monitor Performance

### 5.1 View Logs

1. In RunPod dashboard, click on your endpoint
2. Go to **"Logs"** tab
3. You'll see model loading and inference logs

### 5.2 Monitor Metrics

RunPod provides metrics for:
- Request count
- Execution time
- Error rate
- Worker utilization
- Cost breakdown

## Performance Expectations

| Metric | Value | Notes |
|--------|-------|-------|
| **First Request (Cold Start)** | 30-60 seconds | Downloads models from HuggingFace |
| **Subsequent Requests** | 50-150ms | Warm inference |
| **Batch of 10 headlines** | 200-400ms | Efficient batching |
| **Batch of 50 headlines** | 800-1500ms | Maximum recommended batch |
| **GPU Memory** | 4-6 GB | Out of 24GB available |
| **Cost** | ~$0.0003/second | RTX 4090 rate |

## Cost Estimation

RunPod Serverless charges **only for execution time**:

**Example costs (RTX 4090 @ $0.0003/sec):**
- 1,000 requests/day (50ms each): ~$1.50/day
- 10,000 requests/day (50ms each): ~$15/day
- 100,000 requests/day (50ms each): ~$150/day

**Cold starts** (30-60s) are more expensive but rare if you have consistent traffic.

## Optimization Tips

### 1. Reduce Cold Starts

**Option A: Keep Min Workers = 1**
- Keeps one worker always warm
- Costs ~$26/day (24h × 3600s × $0.0003)
- Good for production with consistent traffic

**Option B: Pre-warm with scheduled requests**
- Send a dummy request every 4-5 minutes
- Keeps endpoint warm
- More cost-effective than min_workers=1

### 2. Optimize Batch Size

- Batch multiple requests together (up to 50)
- Reduces per-request cost
- Better GPU utilization

### 3. Monitor and Scale

- Set max_workers based on peak load
- Use async endpoints for large batches
- Monitor error rates and adjust timeouts

## Troubleshooting

### Build Failed

**Problem**: Docker build fails
**Solution**: 
- Check Dockerfile syntax
- Ensure all dependencies in requirements.txt
- Check RunPod build logs for specific errors

### Cold Start Timeout

**Problem**: First request times out
**Solution**:
- Increase execution timeout to 120s
- Models are large (~2GB), first download takes time

### GPU Out of Memory

**Problem**: Endpoint crashes with OOM error
**Solution**:
- Reduce batch size
- Switch to larger GPU (RTX 4090 has 24GB)

### Low Confidence Predictions

**Problem**: All predictions have low confidence (<40%)
**Solution**:
- This may be expected for ambiguous headlines
- Consider retraining the LoRA adapter
- Check training data quality

### Authentication Errors

**Problem**: Can't access private models
**Solution**:
- Set `HF_TOKEN` environment variable in RunPod
- Get token from [HuggingFace Settings](https://huggingface.co/settings/tokens)

## Updating Your Deployment

### Quick Update

RunPod doesn't auto-deploy on git push. To update:

1. Make changes to your code
2. Push to GitHub
3. In RunPod dashboard → click endpoint
4. Click **"Rebuild"** or **"Redeploy"**
5. Wait for new build (~5 minutes)

### Rolling Updates

For zero-downtime updates:
1. Deploy new version as separate endpoint
2. Test thoroughly
3. Update your application to use new endpoint
4. Delete old endpoint

## Next Steps

- **Integration**: Integrate endpoint into your SNEW app
- **Monitoring**: Set up external monitoring (Uptime Robot, Pingdom)
- **Caching**: Add Redis cache for frequently classified headlines
- **Analytics**: Track classification distribution over time
- **A/B Testing**: Test model improvements with shadow deployment

## Support

- **RunPod Docs**: [docs.runpod.io](https://docs.runpod.io)
- **RunPod Discord**: [discord.gg/runpod](https://discord.gg/runpod)
- **SNEW Team**: Contact your development team

## Checklist

- [ ] Code pushed to GitHub
- [ ] RunPod account created and card added
- [ ] GitHub integration authorized
- [ ] Endpoint deployed successfully
- [ ] Endpoint tested with test_endpoint.py
- [ ] Logs verified (model loads correctly)
- [ ] Cost alerts set up
- [ ] Endpoint URL saved/documented
- [ ] Integration with main app completed

---

**Congratulations!** 🎉 Your SNEW classifier is now live on RunPod!

