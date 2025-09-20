#!/usr/bin/env python3
"""
Check users in MongoDB
"""

from database import db

def check_users():
    try:
        users = db.get_collection('users')
        count = users.count_documents({})
        print(f"Users count: {count}")
        
        print("\nAll users:")
        for user in users.find():
            print(f"  - {user.get('username', 'N/A')} ({user.get('email', 'N/A')}) - ID: {user.get('_id')}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_users()
