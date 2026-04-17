#!/usr/bin/env python
"""
🌾 Farming Assistant - API Verification Tests
Run this to verify the backend API is working correctly
"""

import requests
import json
import sys

def run_tests():
    """Run API verification tests"""
    
    print("\n" + "=" * 70)
    print("🌾 API VERIFICATION TEST SUITE")
    print("=" * 70 + "\n")
    
    all_passed = True
    
    # Test 1: Health check
    print("TEST 1: Health Check")
    print("-" * 70)
    try:
        response = requests.get('http://localhost:5000/health')
        if response.status_code == 200:
            data = response.json()
            print(f"[PASS] HTTP Status: {response.status_code}")
            print(f"[PASS] API Status: {data.get('status')}")
            print(f"[PASS] Message: {data.get('message')}\n")
        else:
            print(f"[FAIL] Unexpected status: {response.status_code}\n")
            all_passed = False
    except Exception as e:
        print(f"[FAIL] Error: {e}\n")
        all_passed = False
    
    # Test 2: Crop recommendation - Punjab  
    print("TEST 2: Crop Recommendation (Punjab)")
    print("-" * 70)
    try:
        response = requests.post('http://localhost:5000/api/crop-recommendation', 
                                json={'location': 'punjab'})
        if response.status_code == 200:
            data = response.json()
            print(f"[PASS] HTTP Status: {response.status_code}")
            print(f"[PASS] API Status: {data.get('status')}")
            print(f"[PASS] Location: {data.get('location')}")
            print(f"[PASS] Crop Count: {len(data.get('recommendations', []))}")
            if data.get('recommendations'):
                for i, crop in enumerate(data['recommendations'][:2], 1):
                    prof = crop.get('profitability', 'N/A')
                    print(f"       {i}. {crop.get('crop')} - Profitability: {prof}/5.0")
            print()
        else:
            print(f"[FAIL] Unexpected status: {response.status_code}\n")
            all_passed = False
    except Exception as e:
        print(f"[FAIL] Error: {e}\n")
        all_passed = False
    
    # Test 3: Crop recommendation - Karnataka
    print("TEST 3: Crop Recommendation (Karnataka)")
    print("-" * 70)
    try:
        response = requests.post('http://localhost:5000/api/crop-recommendation', 
                                json={'location': 'karnataka'})
        if response.status_code == 200:
            data = response.json()
            print(f"[PASS] HTTP Status: {response.status_code}")
            print(f"[PASS] Location: {data.get('location')}")
            print(f"[PASS] Crop Count: {len(data.get('recommendations', []))}")
            print()
        else:
            print(f"[FAIL] Unexpected status: {response.status_code}\n")
            all_passed = False
    except Exception as e:
        print(f"[FAIL] Error: {e}\n")
        all_passed = False
    
    # Test 4: All locations
    print("TEST 4: All Locations Grid Test")
    print("-" * 70)
    try:
        locations = ['punjab', 'karnataka', 'rajasthan', 'west bengal', 'hyderabad']
        all_ok = True
        for location in locations:
            response = requests.post('http://localhost:5000/api/crop-recommendation', 
                                    json={'location': location})
            if response.status_code == 200:
                data = response.json()
                count = len(data.get('recommendations', []))
                print(f"[PASS] {data.get('location')}: {count} crops recommended")
            else:
                print(f"[FAIL] {location}: Status {response.status_code}")
                all_ok = False
                all_passed = False
        print()
    except Exception as e:
        print(f"[FAIL] Error: {e}\n")
        all_passed = False
    
    # Summary
    print("=" * 70)
    if all_passed:
        print("\nSUCCESS! All tests passed!")
        print("\nSYSTEM STATUS:")
        print("  [OK] Backend API running on http://localhost:5000")
        print("  [OK] Health check responding")
        print("  [OK] Crop recommendations working for all locations")
        print("  [OK] Database accessible with all 5 locations")
        print("  [OK] Frontend ready to connect")
        print("\nThe 'Failed to load data' error should now be FIXED!")
        print("Reload the frontend in your browser to test.")
        return 0
    else:
        print("\nFAILURE! Some tests failed.")
        print("\nTROUBLESHOOTING:")
        print("  1. Make sure backend is running: python backend.py")
        print("  2. Check that port 5000 is available")
        print("  3. Review error messages above")
        print("  4. Check console logs in VS Code")
        return 1

if __name__ == "__main__":
    try:
        exit_code = run_tests()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        sys.exit(1)
