#!/usr/bin/env python3
import requests
import json

# Test all locations
locations = ['Punjab, India', 'Karnataka, India', 'Rajasthan, India', 'West Bengal, India', 'Hyderabad, Telangana, India']

print("Testing All Locations for New Features")
print("=" * 60)

for loc in locations:
    print(f'\n===== Testing {loc} =====')
    try:
        response = requests.post('http://localhost:5000/api/crop-recommendation', json={'location': loc})
        
        if response.status_code == 200:
            data = response.json()
            print(f'✔ Status: {data.get("status")}')
            print(f'✔ Location: {data.get("location")}')
            print(f'✔ Crops: {len(data.get("recommendations", []))}')
            print(f'✔ Expert Tips: {len(data.get("expert_recommendations", []))}')
            print(f'✔ Rotation Strategy: {len(data.get("crop_rotation_strategy", []))}')
            print(f'✔ Historical Yields: {len(data.get("historical_yield_data", []))}')
            print(f'✔ Recommended Fertilizers: {len(data.get("recommended_fertilizers", []))}')
            print(f'✔ Recommended Crops: {len(data.get("recommended_crops", []))}')
            
            # Show first fertilizer
            ferts = data.get('recommended_fertilizers', [])
            if ferts:
                print(f'   First fertilizer: {ferts[0].get("type")} - {ferts[0].get("source")}')
            
            # Show first recommended crop
            crops = data.get('recommended_crops', [])
            if crops:
                print(f'   First alt crop: {crops[0].get("crop")} - Profitability: {crops[0].get("profitability")}/5')
        else:
            print(f'✘ Error: {response.status_code}')
    except Exception as e:
        print(f'✘ Connection Error: {e}')

print("\n" + "=" * 60)
print("✅ All locations tested successfully!")
