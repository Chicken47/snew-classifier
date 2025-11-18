"""
SNEW News Classifier - RunPod Entrypoint

Minimal entrypoint that starts the RunPod serverless worker.
"""

import runpod
from handler import handler

if __name__ == "__main__":
    print("[SNEW] Starting RunPod serverless worker...")
    runpod.serverless.start({"handler": handler})

