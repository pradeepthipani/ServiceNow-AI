#!/usr/bin/env python3
import requests
import json

print("🧪 Testing Mexico City API Response\n")

# Test Mexico City location
response = requests.post('http://localhost:5000/api/crop-recommendation', 
                        json={'location': 'mexico city'})
data = response.json()

print(f"Location: {data.get('location')}")
print(f"Region: {data.get('region', 'Not found')}")
print(f"Soil: {data.get('soil')}")
print(f"Weather: {data.get('weather')}")
print(f"Rainfall: {data.get('rainfall')}\n")

print("Top 3 Crops:")
for crop in data.get('recommendations', [])[:3]:
    print(f"  ✓ {crop.get('crop')}: Profitability {crop.get('profitability')}/5 - {crop.get('yield')}")

print("\nHistorical Yield Data (5-Year Trends):")
for item in data.get('historical_yield_data', []):
    print(f"  • {item.get('crop')}")
    print(f"      Avg: {item.get('avg')}")
    print(f"      Trend: {item.get('trend')}")
    print(f"      5-Year Range: {item.get('5yr')}")
    print(f"      Best: {item.get('best')}\n")

print("✅ Data looks correct!" if 'Corn' in str(data.get('recommendations', [])) else "❌ Unexpected crops")
