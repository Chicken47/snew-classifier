#!/usr/bin/env python3
"""
SNEW News Classifier - Remote Endpoint Testing Script

Tests the deployed RunPod endpoint with various inputs.
Measures latency and validates response format.

Usage:
    python test_endpoint.py <ENDPOINT_URL>
    
Example:
    python test_endpoint.py https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/runsync
"""

import sys
import time
import json
import requests
from typing import List, Dict, Any


def test_endpoint(url: str, payload: Dict[str, Any], test_name: str) -> bool:
    """Send request to endpoint and display results."""
    print(f"\n{'='*80}")
    print(f"Test: {test_name}")
    print(f"{'='*80}")
    
    print(f"Payload: {json.dumps(payload, indent=2)[:200]}...")
    
    start_time = time.time()
    
    try:
        response = requests.post(url, json=payload, timeout=120)
        elapsed = time.time() - start_time
        
        if response.status_code != 200:
            print(f"✗ Request failed with status {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return False
        
        result = response.json()
        
        if "error" in result:
            print(f"✗ Endpoint returned error: {result['error']}")
            return False
        
        if "output" not in result:
            print(f"✗ Unexpected response format: {result}")
            return False
        
        predictions = result["output"]["predictions"]
        
        print(f"\n✓ Success! Received {len(predictions)} prediction(s)")
        print(f"Total Latency: {elapsed:.3f}s ({elapsed*1000:.0f}ms)")
        
        # Display predictions
        for i, pred in enumerate(predictions[:10], 1):  # Show first 10
            label = pred.get("label", "N/A")
            score = pred.get("score", 0) * 100
            print(f"  {i}. {label:10s} ({score:5.1f}%)")
        
        if len(predictions) > 10:
            print(f"  ... and {len(predictions) - 10} more")
        
        # Calculate stats
        if predictions:
            labels = [p.get("label") for p in predictions if "label" in p]
            scores = [p.get("score", 0) for p in predictions if "score" in p]
            
            if labels:
                print(f"\nLabel Distribution:")
                for label in ["Inform", "Entertain", "Outrage"]:
                    count = labels.count(label)
                    pct = count / len(labels) * 100 if labels else 0
                    print(f"  {label:10s}: {count:3d} ({pct:5.1f}%)")
            
            if scores:
                avg_confidence = sum(scores) / len(scores) * 100
                print(f"\nAvg Confidence: {avg_confidence:.2f}%")
        
        return True
        
    except requests.exceptions.Timeout:
        elapsed = time.time() - start_time
        print(f"✗ Request timed out after {elapsed:.1f}s")
        return False
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"✗ Error after {elapsed:.3f}s: {e}")
        return False


def main():
    """Run endpoint tests."""
    if len(sys.argv) < 2:
        print("Usage: python test_endpoint.py <ENDPOINT_URL>")
        print("\nExample:")
        print("  python test_endpoint.py https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/runsync")
        print("\nYou can find your endpoint URL in the RunPod dashboard after deployment.")
        sys.exit(1)
    
    endpoint_url = sys.argv[1]
    
    print("\n" + "="*80)
    print("SNEW NEWS CLASSIFIER - REMOTE ENDPOINT TESTING")
    print("="*80)
    print(f"\nEndpoint: {endpoint_url}")
    
    # Test 1: Single headline
    test_endpoint(
        endpoint_url,
        {
            "input": "Prime Minister announces new economic policy"
        },
        "Single Headline"
    )
    
    # Test 2: Batch of headlines
    test_endpoint(
        endpoint_url,
        {
            "input": [
                "Minister caught in bribery scandal",
                "Bollywood star shares vacation photos",
                "RBI raises interest rates by 25 basis points",
                "Mob violence erupts after controversial statement",
                "Cricket team celebrates championship victory"
            ]
        },
        "Batch of Headlines (5)"
    )
    
    # Test 3: Dict input
    test_endpoint(
        endpoint_url,
        {
            "input": {
                "title": "Breaking: Major announcement",
                "body": "Government unveils new infrastructure plan...",
                "id": "test-123"
            }
        },
        "Dict Input (title + body)"
    )
    
    # Test 4: Large batch
    test_endpoint(
        endpoint_url,
        {
            "input": [
                f"Test headline number {i} for batch processing"
                for i in range(1, 21)
            ]
        },
        "Large Batch (20 headlines)"
    )
    
    print("\n" + "="*80)
    print("Testing complete!")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()

