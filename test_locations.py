import requests
import json

locations = ['Punjab', 'Uttar Pradesh', 'Rajasthan', 'Tamil Nadu', 'Delhi', 'Himachal Pradesh', 'Jammu Kashmir']

print("\n" + "="*70)
print("Testing Location-based Crop Recommendations")
print("="*70 + "\n")

for loc in locations:
    try:
        response = requests.post('http://localhost:5000/api/crop-recommendation', 
                               json={'location': loc}, 
                               timeout=5)
        data = response.json()
        
        climate = data.get('climate_zone', 'Unknown')
        crops = data.get('recommendations', [])
        crop_names = [c.get('crop', 'Unknown') for c in crops[:3]]
        
        print(f"Location: {loc:20} | Climate: {climate:15} | Top Crops: {', '.join(crop_names)}")
        
    except Exception as e:
        print(f"Location: {loc:20} | ERROR: {str(e)}")

print("\n" + "="*70)
print("✅ Test Complete!")
print("="*70 + "\n")
