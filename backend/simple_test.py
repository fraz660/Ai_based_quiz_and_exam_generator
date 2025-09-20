#!/usr/bin/env python3
"""
Simple test to check backend startup
"""

try:
    print("Testing imports...")
    from database import db
    print("✅ Database imported")
    
    from models.user import User
    print("✅ User model imported")
    
    from services.auth_service import AuthService
    print("✅ Auth service imported")
    
    print("Testing database connection...")
    users = db.get_collection('users')
    count = users.count_documents({})
    print(f"✅ Database connected, {count} users found")
    
    print("Testing auth service...")
    auth_service = AuthService()
    print("✅ Auth service initialized")
    
    print("All tests passed! Backend should work.")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
