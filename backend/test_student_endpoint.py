#!/usr/bin/env python3
"""
Test student endpoint directly
"""

import requests
import json
from bson import ObjectId

def test_student_endpoint():
    try:
        # First, let's check what tests exist
        print("=== Checking available tests ===")
        tests_url = "http://127.0.0.1:5000/api/tests"
        response = requests.get(tests_url, timeout=10)
        
        if response.status_code == 200:
            tests_data = response.json()
            print(f"Tests response: {json.dumps(tests_data, indent=2)}")
            
            if tests_data.get('success') and tests_data.get('tests'):
                test_id = tests_data['tests'][0]['_id']
                print(f"\n=== Testing student endpoint with test ID: {test_id} ===")
                
                # Test student endpoint
                student_url = f"http://127.0.0.1:5000/api/tests/{test_id}/student"
                print(f"Student URL: {student_url}")
                
                student_response = requests.get(student_url, timeout=10)
                print(f"Status Code: {student_response.status_code}")
                print(f"Response: {student_response.text}")
                
                if student_response.status_code == 200:
                    student_data = student_response.json()
                    print(f"Student test data: {json.dumps(student_data, indent=2)}")
                else:
                    print(f"❌ Student endpoint failed with status: {student_response.status_code}")
            else:
                print("❌ No tests found")
        else:
            print(f"❌ Failed to get tests: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Backend server is not running")
        print("Please start the backend server with: python app.py")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_student_endpoint()
