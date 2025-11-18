#!/usr/bin/env python3
"""
SNEW News Classifier - Local Testing Script

Tests the handler locally by simulating RunPod job format.
Measures performance and validates output format.
"""

import time
import json
from typing import Dict, Any

# Color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text: str):
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.HEADER}{text}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.END}\n")

def print_success(text: str):
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")

def print_error(text: str):
    print(f"{Colors.RED}✗ {text}{Colors.END}")

def print_info(text: str):
    print(f"{Colors.CYAN}ℹ {text}{Colors.END}")

def print_warning(text: str):
    print(f"{Colors.YELLOW}⚠ {text}{Colors.END}")


def test_cold_start():
    """Test cold start time (model loading)."""
    print_header("TEST 1: Cold Start (Model Loading)")
    
    print_info("Importing handler module...")
    start_time = time.time()
    
    from handler import handler
    
    elapsed = time.time() - start_time
    print_success(f"Handler imported in {elapsed:.2f}s")
    
    print_info("Triggering first request to load model...")
    start_time = time.time()
    
    job = {
        "input": "Test headline for cold start"
    }
    
    result = handler(job)
    
    elapsed = time.time() - start_time
    
    if "error" in result:
        print_error(f"Cold start failed: {result['error']}")
        return False, elapsed
    
    print_success(f"Model loaded and first inference completed in {elapsed:.2f}s")
    return True, elapsed


def test_single_string():
    """Test single string input."""
    print_header("TEST 2: Single String Input")
    
    from handler import handler
    
    job = {
        "input": "Prime Minister announces new economic policy reforms"
    }
    
    print_info(f"Input: {job['input']}")
    
    start_time = time.time()
    result = handler(job)
    elapsed = time.time() - start_time
    
    if "error" in result:
        print_error(f"Test failed: {result['error']}")
        return False
    
    pred = result["output"]["predictions"][0]
    print_success(f"Classified as: {pred['label']} ({pred['score']*100:.2f}% confidence)")
    print_info(f"Time: {elapsed*1000:.1f}ms")
    
    return True


def test_batch_strings():
    """Test batch of string inputs."""
    print_header("TEST 3: Batch of Strings")
    
    from handler import handler
    
    headlines = [
        "Minister caught accepting Rs 50 lakh bribe on camera",
        "Virat Kohli scores century in IPL final",
        "RBI raises repo rate by 25 basis points",
        "Bollywood star shares vacation photos on Instagram",
        "Mob lynches man over beef rumour in village",
        "New web series trailer breaks internet records",
        "Parliament passes bill on digital privacy",
        "Religious leader makes controversial statement about women",
        "Cricket team celebrates victory with dance video",
        "Government announces infrastructure development plan"
    ]
    
    job = {
        "input": headlines
    }
    
    print_info(f"Processing {len(headlines)} headlines...")
    
    start_time = time.time()
    result = handler(job)
    elapsed = time.time() - start_time
    
    if "error" in result:
        print_error(f"Test failed: {result['error']}")
        return False
    
    predictions = result["output"]["predictions"]
    
    # Count labels
    label_counts = {"Inform": 0, "Entertain": 0, "Outrage": 0}
    total_confidence = 0
    
    for i, pred in enumerate(predictions):
        label = pred["label"]
        score = pred["score"]
        label_counts[label] += 1
        total_confidence += score
        
        # Color code by label
        if label == "Inform":
            color = Colors.BLUE
        elif label == "Entertain":
            color = Colors.GREEN
        else:  # Outrage
            color = Colors.RED
        
        print(f"  {i+1:2d}. {color}{label:10s}{Colors.END} ({score*100:5.1f}%) - {headlines[i][:60]}...")
    
    avg_confidence = total_confidence / len(predictions)
    avg_time = elapsed / len(headlines)
    
    print(f"\n{Colors.BOLD}Results:{Colors.END}")
    print(f"  Inform:    {label_counts['Inform']:2d} ({label_counts['Inform']/len(headlines)*100:.0f}%)")
    print(f"  Entertain: {label_counts['Entertain']:2d} ({label_counts['Entertain']/len(headlines)*100:.0f}%)")
    print(f"  Outrage:   {label_counts['Outrage']:2d} ({label_counts['Outrage']/len(headlines)*100:.0f}%)")
    print(f"  Avg Confidence: {avg_confidence*100:.2f}%")
    print(f"  Total Time: {elapsed:.3f}s")
    print(f"  Avg Time: {avg_time*1000:.1f}ms per headline")
    
    return True


def test_dict_input():
    """Test dict input with title and body."""
    print_header("TEST 4: Dict Input with Title and Body")
    
    from handler import handler
    
    job = {
        "input": {
            "title": "Breaking: Major policy announcement",
            "body": "The government has announced sweeping changes to economic policy...",
            "id": "test-123"
        }
    }
    
    print_info(f"Title: {job['input']['title']}")
    print_info(f"Body: {job['input']['body'][:50]}...")
    
    start_time = time.time()
    result = handler(job)
    elapsed = time.time() - start_time
    
    if "error" in result:
        print_error(f"Test failed: {result['error']}")
        return False
    
    pred = result["output"]["predictions"][0]
    print_success(f"Classified as: {pred['label']} ({pred['score']*100:.2f}% confidence)")
    print_info(f"ID preserved: {pred['id']}")
    print_info(f"Time: {elapsed*1000:.1f}ms")
    
    return True


def test_empty_input():
    """Test empty input handling."""
    print_header("TEST 5: Empty Input Handling")
    
    from handler import handler
    
    job = {
        "input": ""
    }
    
    print_info("Testing empty string input...")
    result = handler(job)
    
    if "error" not in result and "output" in result:
        pred = result["output"]["predictions"][0]
        print_success(f"Handled gracefully: {pred.get('label', pred.get('note', 'N/A'))}")
    else:
        print_warning("Empty input returned error (acceptable)")
    
    return True


def test_invalid_input():
    """Test invalid input handling."""
    print_header("TEST 6: Invalid Input Handling")
    
    from handler import handler
    
    # Test with number
    job = {
        "input": 12345
    }
    
    print_info("Testing invalid input type (number)...")
    result = handler(job)
    
    if "error" in result:
        print_success(f"Error handled correctly: {result['error']}")
    else:
        print_warning("Invalid input didn't return error")
    
    return True


def main():
    """Run all tests."""
    print(f"\n{Colors.BOLD}{Colors.CYAN}")
    print("╔══════════════════════════════════════════════════════════════════════════════╗")
    print("║                   SNEW NEWS CLASSIFIER - LOCAL TESTING                      ║")
    print("╚══════════════════════════════════════════════════════════════════════════════╝")
    print(f"{Colors.END}")
    
    tests = [
        ("Cold Start", test_cold_start),
        ("Single String", test_single_string),
        ("Batch Processing", test_batch_strings),
        ("Dict Input", test_dict_input),
        ("Empty Input", test_empty_input),
        ("Invalid Input", test_invalid_input),
    ]
    
    results = []
    cold_start_time = 0
    
    for test_name, test_func in tests:
        try:
            if test_name == "Cold Start":
                success, cold_start_time = test_func()
            else:
                success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print_error(f"Test '{test_name}' raised exception: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))
    
    # Summary
    print_header("TEST SUMMARY")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        if success:
            print_success(f"{test_name:20s} PASSED")
        else:
            print_error(f"{test_name:20s} FAILED")
    
    print(f"\n{Colors.BOLD}Overall: {passed}/{total} tests passed{Colors.END}")
    
    if cold_start_time > 0:
        print(f"\n{Colors.BOLD}Performance:{Colors.END}")
        print(f"  Cold Start Time: {cold_start_time:.2f}s")
        if cold_start_time < 60:
            print_success("  Cold start is within acceptable range (<60s)")
        else:
            print_warning("  Cold start is slow (>60s) - consider pre-baking models")
    
    print(f"\n{Colors.BOLD}{Colors.GREEN}Testing complete!{Colors.END}\n")
    
    return passed == total


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)

