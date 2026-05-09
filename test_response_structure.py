"""Test complete response structure"""
from app import app
from fastapi.testclient import TestClient
import json

client = TestClient(app)

response = client.post('/recommend', json={
    'source': 'Yelahanka',
    'destination': 'Indiranagar',
    'time': '8:30 AM',
    'priority': 'budget'
})

if response.status_code == 200:
    data = response.json()
    print("✓ Response received successfully\n")
    print(json.dumps(data, indent=2))
else:
    print(f"✗ Error: {response.status_code}")
    print(response.text)
