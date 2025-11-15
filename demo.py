#!/usr/bin/env python3
"""
Quick demo of the Analytics APIs
"""

import requests
import json
from datetime import datetime

# Base URLs
INGESTION_URL = "http://localhost:8001"
REPORTING_URL = "http://localhost:8002"

def test_health():
    """Test health endpoints"""
    print("=== Health Checks ===")
    
    try:
        ingestion_health = requests.get(f"{INGESTION_URL}/health")
        print(f"Ingestion: {ingestion_health.status_code} - {ingestion_health.json()}")
    except Exception as e:
        print(f"Ingestion Error: {e}")
    
    try:
        reporting_health = requests.get(f"{REPORTING_URL}/health")
        print(f"Reporting: {reporting_health.status_code} - {reporting_health.json()}")
    except Exception as e:
        print(f"Reporting Error: {e}")

def test_event_ingestion():
    """Test event ingestion"""
    print("\n=== Event Ingestion ===")
    
    event_data = {
        "site_id": "site-abc-123",
        "event_type": "page_view",
        "path": "/pricing",
        "user_id": "user-xyz-789",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    
    try:
        response = requests.post(f"{INGESTION_URL}/event", json=event_data)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 202
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_reporting():
    """Test reporting endpoint"""
    print("\n=== Reporting API ===")
    
    try:
        response = requests.get(f"{REPORTING_URL}/stats", params={
            "site_id": "site-abc-123",
            "date": datetime.now().strftime("%Y-%m-%d")
        })
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    print("BlitzTrack Analytics Demo")
    print("=" * 40)
    
    test_health()
    test_event_ingestion()
    test_reporting()
    
    print("\n" + "=" * 40)
    print("Demo completed!")
    print("\nNote: Redis/PostgreSQL errors are expected if those services aren't running locally.")
    print("Use 'docker-compose up -d' for full functionality.")
