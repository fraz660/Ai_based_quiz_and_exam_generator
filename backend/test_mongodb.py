#!/usr/bin/env python3
"""
Test MongoDB connection script
"""

import os
import sys
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_mongodb_connection():
    """Test MongoDB connection"""
    
    # Local MongoDB connection string
    connection_string = "mongodb://localhost:27017/ai_quiz_generator"
    
    try:
        print("🔄 Testing MongoDB connection...")
        
        # Connect to MongoDB
        client = MongoClient(
            connection_string,
            serverSelectionTimeoutMS=10000,
            connectTimeoutMS=20000,
            socketTimeoutMS=30000,
            maxPoolSize=50,
            retryWrites=True
        )
        
        # Test connection
        client.admin.command('ping')
        print("✅ Successfully connected to MongoDB Atlas")
        
        # Get database
        db = client['ai_quiz_generator']
        print(f"✅ Database 'ai_quiz_generator' accessed successfully")
        
        # List collections
        collections = db.list_collection_names()
        print(f"📋 Collections in database: {collections}")
        
        # Test users collection
        users_collection = db['users']
        user_count = users_collection.count_documents({})
        print(f"👥 Users in database: {user_count}")
        
        # Test inserting a test user
        test_user = {
            'username': 'test_mongodb_user',
            'email': 'test_mongodb@example.com',
            'password': 'hashed_password',
            'role': 'student',
            'full_name': 'Test MongoDB User',
            'is_active': True
        }
        
        result = users_collection.insert_one(test_user)
        print(f"✅ Test user inserted with ID: {result.inserted_id}")
        
        # Find the test user
        found_user = users_collection.find_one({'email': 'test_mongodb@example.com'})
        if found_user:
            print(f"✅ Test user found: {found_user['username']}")
        
        # Delete the test user
        delete_result = users_collection.delete_one({'email': 'test_mongodb@example.com'})
        print(f"✅ Test user deleted: {delete_result.deleted_count} document(s)")
        
        # Close connection
        client.close()
        print("🎉 MongoDB connection test completed successfully!")
        
        return True
        
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 MongoDB Connection Test")
    print("=" * 50)
    
    success = test_mongodb_connection()
    
    if success:
        print("=" * 50)
        print("✅ MongoDB connection test PASSED!")
        print("You can now run your Flask application.")
    else:
        print("=" * 50)
        print("❌ MongoDB connection test FAILED!")
        print("Please check your MongoDB Atlas settings and try again.")
        sys.exit(1)
