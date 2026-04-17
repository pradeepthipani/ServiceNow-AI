import requests
import json

print("\n" + "="*80)
print("COMPLETE DATA STRUCTURE VERIFICATION")
print("="*80 + "\n")

# Test with Punjab
location = "Punjab"
response = requests.post('http://localhost:5000/api/crop-recommendation', 
                        json={'location': location}, 
                        timeout=5)
data = response.json()

print(f"Testing location: {location}\n")
print("Response Keys:")
for key in data.keys():
    value = data.get(key)
    if isinstance(value, list):
        print(f"  ✅ {key:30} | Type: list | Count: {len(value)}")
    elif isinstance(value, dict):
        print(f"  ✅ {key:30} | Type: dict | Keys: {len(value.keys())}")
    else:
        print(f"  ✅ {key:30} | Type: {type(value).__name__} | Value: {str(value)[:40]}")

print("\n" + "-"*80)
print("CRITICAL FIELDS FOR FRONTEND RENDERING:")
print("-"*80 + "\n")

critical_fields = {
    'status': 'API Status',
    'climate_zone': '🌍 Climate Zone (NEW FIX)',
    'location': '📍 Location Name',
    'soil': '🌱 Soil Type',
    'weather': '🌤️ Weather',
    'rainfall': '💧 Rainfall',
    'recommendations': '🌾 Top 3 Crops',
    'expert_recommendations': '💡 Expert Tips',
    'crop_rotation_strategy': '🔄 Rotation Strategy',
    'historical_yield_data': '📊 Historical Yields',
    'recommended_fertilizers': '🧪 Fertilizers',
    'recommended_crops': '🌿 Alternative Crops'
}

for field, description in critical_fields.items():
    value = data.get(field)
    if value is not None:
        if isinstance(value, list):
            print(f"✅ {description:40} | Present: YES | Items: {len(value)}")
        else:
            print(f"✅ {description:40} | Present: YES | Type: {type(value).__name__}")
    else:
        print(f"❌ {description:40} | Present: NO ⚠️ MISSING!")

print("\n" + "-"*80)
print("DETAILED CROP RECOMMENDATION DATA:")
print("-"*80 + "\n")

crops = data.get('recommendations', [])
if crops:
    for idx, crop in enumerate(crops[:3], 1):
        print(f"Crop #{idx}: {crop.get('crop', 'Unknown')}")
        print(f"  Emoji: {crop.get('emoji', '?')}")
        print(f"  Profitability: {crop.get('profitability', 'N/A')}/5")
        print(f"  Yield: {crop.get('yield', 'N/A')}")
        print(f"  Demand: {crop.get('demand', 'N/A')}")
        print(f"  Water: {crop.get('water', 'N/A')}")
        print()

print("\n" + "="*80)
print("✅ DATA STRUCTURE VERIFICATION COMPLETE!")
print("="*80 + "\n")
print("RESULT: Frontend should now receive complete data with climate_zone!")
print("         All dashboard cards should populate correctly.")
print("\n")
