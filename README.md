# SNEW News Classifier

Production-ready news headline classifier for Indian news media. Classifies headlines into three categories:

- **Inform**: Factual, neutral, balanced content
- **Entertain**: Light-hearted, celebrity, sports, lifestyle  
- **Outrage**: Emotionally charged, provocative, morally indignant

## Model Architecture

- **Base Model**: `aryanator/bert_mlm_longnews` - Domain-adapted BERT for Indian news
- **Adapter**: `aryanator/bert_lora_snew_classifier` - LoRA fine-tuned 3-class classifier
- **Framework**: PyTorch + Transformers + PEFT
- **Deployment**: RunPod Serverless with GPU acceleration

## Quick Start

### Local Testing

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run local tests:
```bash
python test_local.py
```

This will:
- Download models from HuggingFace (first run only, ~30-60s)
- Run comprehensive tests
- Display performance metrics

### Deploy to RunPod

See [DEPLOY.md](DEPLOY.md) for detailed deployment instructions.

Quick version:
1. Push this repo to GitHub
2. Go to [RunPod Serverless](https://www.runpod.io/console/serverless)
3. Click "Deploy" → "GitHub Repo"
4. Select your repository
5. Deploy with RTX 4090 GPU

## API Usage

### Input Format

The endpoint accepts multiple input formats:

**Single string:**
```json
{
  "input": "Prime Minister announces new policy"
}
```

**List of strings:**
```json
{
  "input": [
    "Minister caught in scandal",
    "Virat Kohli scores century",
    "RBI raises interest rates"
  ]
}
```

**Dict with title/body:**
```json
{
  "input": {
    "title": "Breaking: Major announcement",
    "body": "Full article text here...",
    "id": "optional-id"
  }
}
```

**Dict with items:**
```json
{
  "input": {
    "items": ["headline1", "headline2"]
  }
}
```

### Output Format

```json
{
  "output": {
    "predictions": [
      {
        "id": "unique-id",
        "label": "Inform",
        "score": 0.8532
      }
    ]
  }
}
```

### Example: cURL

```bash
curl -X POST https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/runsync \
  -H "Content-Type: application/json" \
  -d '{
    "input": "Minister announces infrastructure development plan"
  }'
```

### Example: Python

```python
import requests

endpoint_url = "https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/runsync"

payload = {
    "input": [
        "Breaking: Major policy announcement",
        "Bollywood star shares vacation photos",
        "Violent clash erupts in protest"
    ]
}

response = requests.post(endpoint_url, json=payload)
result = response.json()

for pred in result["output"]["predictions"]:
    print(f"{pred['label']}: {pred['score']*100:.1f}%")
```

### Example: JavaScript

```javascript
const endpointUrl = "https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/runsync";

const payload = {
  input: [
    "Breaking: Major policy announcement",
    "Bollywood star shares vacation photos"
  ]
};

fetch(endpointUrl, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(payload)
})
  .then(res => res.json())
  .then(data => {
    data.output.predictions.forEach(pred => {
      console.log(`${pred.label}: ${(pred.score * 100).toFixed(1)}%`);
    });
  });
```

## Performance Benchmarks

Based on RTX 4090 GPU:

| Metric | Value |
|--------|-------|
| Cold Start (first request) | 30-60 seconds |
| Warm Inference (single) | 50-150ms |
| Warm Inference (batch of 10) | 200-400ms |
| Warm Inference (batch of 50) | 800-1500ms |
| GPU Memory Usage | ~4-6 GB |
| Cost per second | ~$0.0003 |

**Note**: Cold start includes model download from HuggingFace (~2GB). Subsequent requests are much faster.

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `BASE_MODEL` | HuggingFace model ID for base BERT | `aryanator/bert_mlm_longnews` |
| `LORA_REPO` | HuggingFace LoRA adapter ID | `aryanator/bert_lora_snew_classifier` |
| `MODEL_ROOT` | Directory for model storage | `/models` |
| `HF_TOKEN` | HuggingFace token (for private repos) | None |

## Troubleshooting

### Cold start is slow
- **Cause**: Models are downloaded from HuggingFace on first request
- **Solution**: Consider pre-baking models into Docker image (increases image size)

### Low confidence scores (<40%)
- **Cause**: Ambiguous headlines or model uncertainty
- **Solution**: This is expected for some headlines. Consider threshold-based filtering.

### GPU out of memory
- **Cause**: Batch size too large
- **Solution**: Reduce batch size to <50 headlines per request

### Request timeout
- **Cause**: Cold start taking too long
- **Solution**: Set timeout to at least 120 seconds for first request

## Project Structure

```
snew_classifier_runpod/
├── handler.py          # Core classification logic
├── run.py             # RunPod entrypoint
├── requirements.txt   # Python dependencies
├── Dockerfile         # Production container
├── .dockerignore      # Docker build exclusions
├── runpod.toml        # RunPod configuration
├── test_local.py      # Local testing script
├── test_endpoint.py   # Remote endpoint tester
├── README.md          # This file
└── DEPLOY.md          # Deployment guide
```

## Development

### Running Tests Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
python test_local.py

# Test specific scenario
python -c "from handler import handler; print(handler({'input': 'test'}))"
```

### Testing Deployed Endpoint

```bash
python test_endpoint.py https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/runsync
```

## Contributing

This is part of the SNEW (New News) project - a platform to combat polarized, biased, and rage-bait news in India.

## License

Proprietary - Part of SNEW project

## Support

For issues or questions, contact the SNEW development team.

