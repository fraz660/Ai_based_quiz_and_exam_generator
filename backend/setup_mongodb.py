#!/usr/bin/env python3
"""
MongoDB Atlas Setup Script
This script creates the required collections and indexes for the AI Quiz Generator application.
"""

import os
import sys
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
import ssl
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_mongodb():
    """Setup MongoDB collections and indexes"""
    
    # MongoDB connection string
    connection_string = "mongodb+srv://princerajkumar9430412_db_user:CTVojbJMoSSpZS9o@aibesedtestandquizgener.o4ytprm.mongodb.net/?retryWrites=true&w=majority"
    
    try:
        # Connect to MongoDB
        client = MongoClient(
            connection_string,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=10000,
            socketTimeoutMS=20000
        )
        
        # Test connection
        client.admin.command('ping')
        logger.info("✅ Successfully connected to MongoDB Atlas")
        
        # Get database
        db = client['ai_quiz_generator']
        
        # Create collections
        collections_to_create = ['users', 'tests', 'test_results']
        
        for collection_name in collections_to_create:
            if collection_name not in db.list_collection_names():
                db.create_collection(collection_name)
                logger.info(f"✅ Created collection: {collection_name}")
            else:
                logger.info(f"ℹ️  Collection already exists: {collection_name}")
        
        # Create indexes for users collection
        users_collection = db['users']
        
        # Email unique index
        try:
            users_collection.create_index([("email", 1)], unique=True)
            logger.info("✅ Created unique index on users.email")
        except Exception as e:
            logger.warning(f"⚠️  Email index might already exist: {e}")
        
        # Username unique index
        try:
            users_collection.create_index([("username", 1)], unique=True)
            logger.info("✅ Created unique index on users.username")
        except Exception as e:
            logger.warning(f"⚠️  Username index might already exist: {e}")
        
        # Role index
        users_collection.create_index([("role", 1)])
        logger.info("✅ Created index on users.role")
        
        # Create indexes for tests collection
        tests_collection = db['tests']
        
        # Teacher ID index
        tests_collection.create_index([("teacher_id", 1)])
        logger.info("✅ Created index on tests.teacher_id")
        
        # Active tests index
        tests_collection.create_index([("is_active", 1)])
        logger.info("✅ Created index on tests.is_active")
        
        # Created date index
        tests_collection.create_index([("created_at", -1)])
        logger.info("✅ Created index on tests.created_at")
        
        # Create indexes for test_results collection
        test_results_collection = db['test_results']
        
        # Test ID index
        test_results_collection.create_index([("test_id", 1)])
        logger.info("✅ Created index on test_results.test_id")
        
        # Student ID index
        test_results_collection.create_index([("student_id", 1)])
        logger.info("✅ Created index on test_results.student_id")
        
        # Composite index for student test results
        test_results_collection.create_index([("test_id", 1), ("student_id", 1)])
        logger.info("✅ Created composite index on test_results (test_id, student_id)")
        
        # Submitted date index
        test_results_collection.create_index([("submitted_at", -1)])
        logger.info("✅ Created index on test_results.submitted_at")
        
        # List all collections
        collections = db.list_collection_names()
        logger.info(f"📋 All collections in database: {collections}")
        
        # List all indexes
        for collection_name in collections:
            collection = db[collection_name]
            indexes = list(collection.list_indexes())
            logger.info(f"📊 Indexes in {collection_name}: {len(indexes)}")
            for index in indexes:
                logger.info(f"   - {index['name']}: {index['key']}")
        
        logger.info("🎉 MongoDB setup completed successfully!")
        
        # Close connection
        client.close()
        
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        logger.error(f"❌ Failed to connect to MongoDB: {e}")
        logger.error("Please check your internet connection and MongoDB Atlas settings")
        return False
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("🚀 Setting up MongoDB Atlas for AI Quiz Generator...")
    print("=" * 60)
    
    success = setup_mongodb()
    
    if success:
        print("=" * 60)
        print("✅ MongoDB setup completed successfully!")
        print("You can now run your Flask application with MongoDB support.")
    else:
        print("=" * 60)
        print("❌ MongoDB setup failed!")
        print("Please check the error messages above and try again.")
        sys.exit(1)
