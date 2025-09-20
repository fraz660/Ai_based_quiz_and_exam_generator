#!/usr/bin/env python3
"""
Direct login test
"""

import requests
import json

def test_login():
    try:
        url = "http://127.0.0.1:5000/api/auth/login"
        data = {
            "email": "test9@example.com",
            "password": "password123"
        }
        
        print("Testing login...")
        print(f"URL: {url}")
        print(f"Data: {data}")
        
        response = requests.post(url, json=data, timeout=10)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        print(f"Response Text: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Login successful!")
            print(f"Success: {result.get('success')}")
            print(f"Message: {result.get('message')}")
            print(f"User: {result.get('user', {}).get('username')}")
            print(f"Role: {result.get('user', {}).get('role')}")
            print(f"Token: {result.get('access_token', 'N/A')[:50]}...")
        else:
            print("❌ Login failed!")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Backend server is not running")
        print("Please start the backend server with: python app.py")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_login()
