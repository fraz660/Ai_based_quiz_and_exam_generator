#!/usr/bin/env python3
"""
Test specific test endpoint
"""

import requests
import json

def test_specific_endpoint():
    try:
        # Test with the specific test ID we found
        test_id = "68b1b3143efb91924d3e4484"
        
        print(f"=== Testing specific test ID: {test_id} ===")
        
        # Test student endpoint
        student_url = f"http://127.0.0.1:5000/api/tests/{test_id}/student"
        print(f"Student URL: {student_url}")
        
        student_response = requests.get(student_url, timeout=10)
        print(f"Status Code: {student_response.status_code}")
        print(f"Response: {student_response.text}")
        
        if student_response.status_code == 200:
            student_data = student_response.json()
            print(f"✅ Student test data: {json.dumps(student_data, indent=2)}")
        else:
            print(f"❌ Student endpoint failed with status: {student_response.status_code}")
            
        # Also test the admin endpoint
        admin_url = f"http://127.0.0.1:5000/api/tests/{test_id}"
        print(f"\nAdmin URL: {admin_url}")
        
        admin_response = requests.get(admin_url, timeout=10)
        print(f"Status Code: {admin_response.status_code}")
        print(f"Response: {admin_response.text}")
        
        if admin_response.status_code == 200:
            admin_data = admin_response.json()
            print(f"✅ Admin test data: {json.dumps(admin_data, indent=2)}")
        else:
            print(f"❌ Admin endpoint failed with status: {admin_response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Backend server is not running")
        print("Please start the backend server with: python app.py")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_specific_endpoint()
