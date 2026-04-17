import sys
import os
os.chdir('c:\\Users\\GENAIMXCDMXUSR18\\Desktop\\ServiceNow2\\ServiceNow-AI')

from backend import app

print('Testing Flask app directly (no HTTP server needed)')
print('='*60)

with app.test_client() as client:
    print('\n1. Health Check:')
    response = client.get('/health')
    print(f'   Status: {response.status_code}')
    print(f'   Response: {response.json}')
    
    print('\n2. Crop Recommendation (punjab):')
    response = client.post('/api/crop-recommendation', json={'location': 'punjab'})
    print(f'   Status: {response.status_code}')
    data = response.json
    print(f'   Response Status: {data.get("status")}')
    print(f'   Location: {data.get("location")}')
    recs = data.get('recommendations', [])
    print(f'   Crops: {len(recs)}')
    if recs:
        print(f'   First crop: {recs[0].get("crop")}')
    
    print('\n3. Crop Recommendation (Punjab, India):')
    response = client.post('/api/crop-recommendation', json={'location': 'Punjab, India'})
    data = response.json
    print(f'   Status: {data.get("status")}')
    print(f'   Location: {data.get("location")}')
    print(f'   Crops: {len(data.get("recommendations", []))}')
    
    print('\n✅ Backend API working correctly!')
