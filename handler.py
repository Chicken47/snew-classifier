"""
SNEW News Classifier - RunPod Serverless Handler

Production-ready handler for classifying Indian news headlines into:
- Inform: Factual, neutral, balanced content
- Entertain: Light-hearted, celebrity, sports, lifestyle
- Outrage: Emotionally charged, provocative, morally indignant

Models:
- Base: aryanator/bert_mlm_longnews (domain-adapted BERT for Indian news)
- Adapter: aryanator/bert_lora_snew_classifier (LoRA fine-tuned classifier)

Environment Variables:
- BASE_MODEL: HuggingFace model ID (default: aryanator/bert_mlm_longnews)
- LORA_REPO: HuggingFace LoRA adapter ID (default: aryanator/bert_lora_snew_classifier)
- MODEL_ROOT: Directory for model storage (default: /models)
- HF_TOKEN: HuggingFace token for private repos (optional)
"""

import os
import time
import json
import traceback
from typing import Dict, List, Union, Any

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from peft import PeftModel
from huggingface_hub import snapshot_download

# Configuration
BASE_MODEL = os.getenv("BASE_MODEL", "aryanator/bert_mlm_longnews")
LORA_REPO = os.getenv("LORA_REPO", "aryanator/bert_lora_snew_classifier")

# Use /models for production (RunPod), ./models for local development
if os.getenv("MODEL_ROOT"):
    MODEL_ROOT = os.getenv("MODEL_ROOT")
else:
    # Check if /models is writable (production), otherwise use local directory
    try:
        os.makedirs("/models", exist_ok=True)
        MODEL_ROOT = "/models"
    except (OSError, PermissionError):
        # Local development - use models directory in current folder
        MODEL_ROOT = os.path.join(os.path.dirname(__file__), "models")

HF_TOKEN = os.getenv("HF_TOKEN", None)

BASE_DIR = os.path.join(MODEL_ROOT, "base")
LORA_DIR = os.path.join(MODEL_ROOT, "lora")

LABEL_MAP = {
    "0": "Inform",
    "1": "Entertain",
    "2": "Outrage"
}

# Global model state
_tokenizer = None
_model = None
_device = None

print(f"[SNEW] Initializing handler")
print(f"[SNEW] BASE_MODEL: {BASE_MODEL}")
print(f"[SNEW] LORA_REPO: {LORA_REPO}")
print(f"[SNEW] MODEL_ROOT: {MODEL_ROOT}")


def ensure_models_downloaded():
    """Download models from HuggingFace if not already present."""
    os.makedirs(MODEL_ROOT, exist_ok=True)
    
    # Download base model
    if not os.path.exists(BASE_DIR) or not os.listdir(BASE_DIR):
        print(f"[SNEW] Downloading base model: {BASE_MODEL}")
        start_time = time.time()
        snapshot_download(
            repo_id=BASE_MODEL,
            local_dir=BASE_DIR,
            token=HF_TOKEN
        )
        elapsed = time.time() - start_time
        print(f"[SNEW] Base model downloaded in {elapsed:.2f}s")
    else:
        print(f"[SNEW] Base model already present at {BASE_DIR}")
    
    # Download LoRA adapter
    if not os.path.exists(LORA_DIR) or not os.listdir(LORA_DIR):
        print(f"[SNEW] Downloading LoRA adapter: {LORA_REPO}")
        start_time = time.time()
        snapshot_download(
            repo_id=LORA_REPO,
            local_dir=LORA_DIR,
            token=HF_TOKEN
        )
        elapsed = time.time() - start_time
        print(f"[SNEW] LoRA adapter downloaded in {elapsed:.2f}s")
    else:
        print(f"[SNEW] LoRA adapter already present at {LORA_DIR}")


def load_model():
    """Load tokenizer and model into global state."""
    global _tokenizer, _model, _device
    
    if _model is not None and _tokenizer is not None:
        print("[SNEW] Model already loaded")
        return
    
    print("[SNEW] Loading model...")
    load_start = time.time()
    
    # Ensure models are downloaded
    ensure_models_downloaded()
    
    # Determine device
    _device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[SNEW] Using device: {_device}")
    
    # Load tokenizer
    print("[SNEW] Loading tokenizer...")
    _tokenizer = AutoTokenizer.from_pretrained(BASE_DIR, local_files_only=True)
    
    # Load base model with 3 labels
    print("[SNEW] Loading base model with 3 labels (Inform/Entertain/Outrage)...")
    torch_dtype = torch.float16 if _device == "cuda" else torch.float32
    base_model = AutoModelForSequenceClassification.from_pretrained(
        BASE_DIR,
        local_files_only=True,
        torch_dtype=torch_dtype,
        num_labels=3
    )
    
    # Apply LoRA adapter
    print("[SNEW] Applying LoRA adapter...")
    _model = PeftModel.from_pretrained(
        base_model,
        LORA_DIR,
        device_map="auto" if _device == "cuda" else None
    )
    _model.eval()
    
    # Log GPU memory if available
    if _device == "cuda":
        allocated = torch.cuda.memory_allocated() / 1024**3
        reserved = torch.cuda.memory_reserved() / 1024**3
        print(f"[SNEW] GPU Memory - Allocated: {allocated:.2f}GB, Reserved: {reserved:.2f}GB")
    
    elapsed = time.time() - load_start
    print(f"[SNEW] Model loaded successfully in {elapsed:.2f}s")


def predict_single(text: str) -> Dict[str, Union[str, float]]:
    """
    Classify a single text and return label with confidence score.
    
    Args:
        text: Input text to classify
        
    Returns:
        Dictionary with 'label' and 'score' keys
    """
    if _model is None or _tokenizer is None:
        raise RuntimeError("Model not loaded. Call load_model() first.")
    
    # Tokenize
    inputs = _tokenizer(
        text,
        truncation=True,
        padding=True,
        max_length=512,
        return_tensors="pt"
    )
    
    # Move to device
    inputs = {k: v.to(_device) for k, v in inputs.items()}
    
    # Inference
    with torch.no_grad():
        outputs = _model(**inputs)
        logits = outputs.logits.squeeze().cpu()
    
    # Get probabilities and prediction
    probs = torch.softmax(logits, dim=-1)
    pred_idx = torch.argmax(probs).item()
    confidence = probs[pred_idx].item()
    
    # Map to label
    label = LABEL_MAP.get(str(pred_idx), "Inform")
    
    return {"label": label, "score": confidence}


def process_item(item: Union[str, Dict]) -> Dict[str, Any]:
    """
    Process a single item (string or dict) and return classification result.
    
    Args:
        item: String headline or dict with 'title'/'body'/'text' fields
        
    Returns:
        Dictionary with id, label, score, and optional error
    """
    # Generate unique ID
    item_id = str(int(time.time() * 1000000))
    
    # Extract text
    if isinstance(item, str):
        text = item
    elif isinstance(item, dict):
        item_id = item.get("id") or item.get("uuid") or item_id
        text = item.get("text") or (
            (item.get("title") or "") + "\n\n" + (item.get("body") or "")
        )
    else:
        return {
            "id": item_id,
            "error": f"Invalid item type: {type(item)}. Expected str or dict."
        }
    
    # Validate text
    text = text.strip()
    if not text:
        return {
            "id": item_id,
            "label": "Inform",
            "score": 0.0,
            "note": "Empty input, defaulting to Inform"
        }
    
    # Classify
    try:
        result = predict_single(text)
        return {
            "id": item_id,
            "label": result["label"],
            "score": result["score"]
        }
    except Exception as e:
        print(f"[SNEW] Error processing item {item_id}: {e}")
        traceback.print_exc()
        return {
            "id": item_id,
            "error": str(e)
        }


def handler(job: Dict[str, Any]) -> Dict[str, Any]:
    """
    RunPod serverless handler entrypoint.
    
    Expected input formats:
    1. Single string: {"input": "headline text"}
    2. List of strings: {"input": ["headline1", "headline2"]}
    3. Dict with items: {"input": {"items": ["headline1", "headline2"]}}
    4. Dict with single item: {"input": {"text": "headline"}}
    
    Returns:
        {"output": {"predictions": [{"id": "...", "label": "...", "score": 0.0}]}}
    """
    request_start = time.time()
    
    # Load model on first request
    try:
        load_model()
    except Exception as e:
        print(f"[SNEW] Model load failed: {e}")
        traceback.print_exc()
        return {"error": f"Model load failed: {str(e)}"}
    
    # Extract input
    job_input = job.get("input", {})
    
    # Normalize input to list of items
    if isinstance(job_input, str):
        items = [job_input]
    elif isinstance(job_input, list):
        items = job_input
    elif isinstance(job_input, dict):
        if "items" in job_input:
            items = job_input["items"]
        elif "text" in job_input or "title" in job_input:
            items = [job_input]
        else:
            items = [job_input]
    else:
        return {"error": f"Invalid input type: {type(job_input)}"}
    
    # Validate items
    if not items:
        return {"error": "No items to process"}
    
    print(f"[SNEW] Processing {len(items)} item(s)...")
    
    # Process all items
    predictions = []
    for item in items:
        result = process_item(item)
        predictions.append(result)
    
    elapsed = time.time() - request_start
    avg_time = elapsed / len(items)
    
    print(f"[SNEW] Processed {len(items)} items in {elapsed:.3f}s "
          f"(avg: {avg_time*1000:.1f}ms per item)")
    
    return {
        "output": {
            "predictions": predictions
        }
    }

