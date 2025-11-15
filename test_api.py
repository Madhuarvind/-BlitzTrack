#!/usr/bin/env python3
"""
Test script for the Analytics API
"""

import requests
import json
import time
from datetime import datetime

# Base URLs
INGESTION_URL = "http://localhost:8001"
REPORTING_URL = "http://localhost:8002"

def test_ingestion():
    """Test the ingestion endpoint"""
    print("Testing Ingestion Endpoint...")
    
    # Sample event data
    event_data = {
        "site_id": "site-abc-123",
        "event_type": "page_view",
        "path": "/pricing",
        "user_id": "user-xyz-789",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    
    try:
        response = requests.post(f"{INGESTION_URL}/event", json=event_data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 202
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_multiple_events():
    """Test ingesting multiple events"""
    print("\nTesting Multiple Events...")
    
    events = [
        {
            "site_id": "site-abc-123",
            "event_type": "page_view",
            "path": "/pricing",
            "user_id": f"user-{i}",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        for i in range(10)
    ]
    
    success_count = 0
    for i, event in enumerate(events):
        try:
            response = requests.post(f"{INGESTION_URL}/event", json=event)
            if response.status_code == 202:
                success_count += 1
            print(f"Event {i+1}: {response.status_code}")
        except Exception as e:
            print(f"Event {i+1} Error: {e}")
    
    print(f"Successfully queued {success_count}/{len(events)} events")
    return success_count == len(events)

def test_reporting():
    """Test the reporting endpoint"""
    print("\nTesting Reporting Endpoint...")
    
    # Wait a bit for events to be processed
    print("Waiting 5 seconds for events to be processed...")
    time.sleep(5)
    
    try:
        response = requests.get(f"{REPORTING_URL}/stats", params={
            "site_id": "site-abc-123",
            "date": datetime.now().strftime("%Y-%m-%d")
        })
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_health_checks():
    """Test health check endpoints"""
    print("\nTesting Health Checks...")
    
    try:
        ingestion_health = requests.get(f"{INGESTION_URL}/health")
        reporting_health = requests.get(f"{REPORTING_URL}/health")
        
        print(f"Ingestion Health: {ingestion_health.status_code} - {ingestion_health.json()}")
        print(f"Reporting Health: {reporting_health.status_code} - {reporting_health.json()}")
        
        return ingestion_health.status_code == 200 and reporting_health.status_code == 200
    except Exception as e:
        print(f"Health check error: {e}")
        return False

if __name__ == "__main__":
    print("=== Analytics API Test Suite ===\n")
    
    # Run all tests
    tests = [
        ("Health Checks", test_health_checks),
        ("Single Event Ingestion", test_ingestion),
        ("Multiple Events", test_multiple_events),
        ("Reporting API", test_reporting),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        result = test_func()
        results.append((test_name, result))
        print(f"Result: {'PASS' if result else 'FAIL'}")
    
    # Summary
    print("\n=== Test Summary ===")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed!")
    else:
        print("❌ Some tests failed. Check the logs above.")
