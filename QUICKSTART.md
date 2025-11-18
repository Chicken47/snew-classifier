# SNEW Classifier - Quick Start

Get your classifier running in 5 minutes!

## Option 1: Test Locally (Fastest)

```bash
cd snew_classifier_runpod

# Install dependencies
pip install -r requirements.txt

# Run tests (will download models on first run)
python test_local.py
```

Expected output:
- ✓ Cold Start: 30-60 seconds (downloads models)
- ✓ All tests pass
- ✓ See classification results

## Option 2: Deploy to RunPod

### Prerequisites
- GitHub account
- RunPod account ([sign up](https://www.runpod.io))

### Steps

1. **Push to GitHub:**
```bash
git init
git add .
git commit -m "SNEW classifier"
git remote add origin https://github.com/YOUR_USERNAME/snew-classifier.git
git push -u origin main
```

2. **Deploy on RunPod:**
- Go to [RunPod Console](https://www.runpod.io/console/serverless)
- Click "Deploy" → "GitHub Repo"
- Authorize GitHub
- Select your repository
- Choose RTX 4090 GPU
- Deploy (wait 5-7 minutes)

3. **Test Your Endpoint:**
```bash
python test_endpoint.py https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/runsync
```

## Quick Test with cURL

```bash
curl -X POST https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/runsync \
  -H "Content-Type: application/json" \
  -d '{
    "input": [
      "Minister announces infrastructure development plan",
      "Bollywood star shares vacation photos",
      "Violent clash erupts over controversial statement"
    ]
  }'
```

## Expected Response

```json
{
  "output": {
    "predictions": [
      {"id": "...", "label": "Inform", "score": 0.82},
      {"id": "...", "label": "Entertain", "score": 0.75},
      {"id": "...", "label": "Outrage", "score": 0.88}
    ]
  }
}
```

## What's Next?

1. **Read Full Docs**: See [README.md](README.md) for detailed API usage
2. **Deployment Guide**: See [DEPLOY.md](DEPLOY.md) for step-by-step deployment
3. **Integrate**: Use the endpoint in your SNEW app

## Cost Estimate

- RTX 4090: ~$0.0003/second
- 1,000 requests/day @ 50ms each: ~$1.50/day
- Cold starts (first request): free if idle timeout is short

## Need Help?

- Check [README.md](README.md) for troubleshooting
- Review [DEPLOY.md](DEPLOY.md) for deployment issues
- Contact SNEW development team

---

**Built for SNEW** - Combating polarized news in India 🇮🇳

