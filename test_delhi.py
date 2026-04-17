#!/usr/bin/env python3
import requests
import json

print("🧪 Testing Delhi API Response\n")

# Test various Delhi formats
locations = ['delhi', 'Delhi', 'Delhi, India', 'delhi, india']

for loc in locations:
    print(f"Testing: '{loc}'")
    response = requests.post('http://localhost:5000/api/crop-recommendation', 
                            json={'location': loc})
    data = response.json()
    
    print(f"  Location received: {data.get('location')}")
    print(f"  Region: {data.get('region')}")
    print(f"  Historical Yield Data count: {len(data.get('historical_yield_data', []))}")
    
    if data.get('historical_yield_data'):
        item = data.get('historical_yield_data')[0]
        print(f"  First item fields: {list(item.keys())}")
        print(f"  Sample: {item}\n")
    else:
        print(f"  ERROR: No historical yield data!\n")
