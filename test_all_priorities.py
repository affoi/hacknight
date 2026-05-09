"""Test all 5 priority modes"""
from app import app
from fastapi.testclient import TestClient

client = TestClient(app)

priorities = ["time", "budget", "comfort", "safety", "shortest_distance"]

for priority in priorities:
    print(f"\n{'='*60}")
    print(f"Testing priority: {priority.upper()}")
    print('='*60)
    
    response = client.post('/recommend', json={
        'source': 'Yelahanka',
        'destination': 'Indiranagar',
        'time': '8:30 AM',
        'priority': priority
    })
    
    if response.status_code == 200:
        data = response.json()
        rec = data['recommended_route']
        print(f"✓ Status: {response.status_code}")
        print(f"✓ Primary Route: {rec['transport_mode']}")
        print(f"✓ ETA: {rec['eta_minutes']} min")
        print(f"✓ Cost: ₹{rec['estimated_cost']}")
        print(f"✓ Distance: {rec['estimated_distance_km']} km")
        print(f"✓ Comfort: {rec['comfort_level']}")
        print(f"✓ Transfers: {rec['transfers']}")
        print(f"✓ Alternative routes: {len(data['alternative_routes'])}")
    else:
        print(f"✗ Error: {response.status_code}")
        print(f"  {response.text}")

print(f"\n{'='*60}")
print("All priority tests completed!")
print('='*60)
