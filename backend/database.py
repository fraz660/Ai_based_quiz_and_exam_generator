"""
MongoDB Database Configuration and Connection
"""

import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.client = None
        self.db = None
        self.connect()
    
    def connect(self):
        """Connect to MongoDB Atlas"""
        try:
            # Local MongoDB connection string
            connection_string = "mongodb+srv://princerajkumar9430412_db_user:0FOQ6D0eqZtsk6PC@aibasedquizandtest.rkqgv0n.mongodb.net/"
            
            # Connect to MongoDB with simplified configuration
            self.client = MongoClient(
                connection_string,
                serverSelectionTimeoutMS=10000,
                connectTimeoutMS=20000,
                socketTimeoutMS=30000
            )
            
            # Test the connection
            self.client.admin.command('ping')
            
            # Get database
            self.db = self.client['ai_quiz_generator']
            
            logger.info("Successfully connected to MongoDB Atlas")
            
            # Create indexes for better performance
            self._create_indexes()
            
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise Exception(f"Cannot start application without MongoDB connection: {e}")
        except Exception as e:
            logger.error(f"Unexpected error connecting to MongoDB: {e}")
            raise Exception(f"Cannot start application without MongoDB connection: {e}")
    
    def _create_indexes(self):
        """Create database indexes for better performance"""
        try:
            # Users collection indexes
            self.db.users.create_index("email", unique=True)
            self.db.users.create_index("username", unique=True)
            
            # Tests collection indexes
            self.db.tests.create_index("created_by")
            self.db.tests.create_index("subject")
            self.db.tests.create_index("created_at")
            
            # Test results collection indexes
            self.db.test_results.create_index("test_id")
            self.db.test_results.create_index("student_id")
            self.db.test_results.create_index("submitted_at")
            self.db.test_results.create_index([("test_id", 1), ("student_id", 1)], unique=True)
            
            logger.info("Database indexes created successfully")
            
        except Exception as e:
            logger.error(f"Error creating indexes: {e}")
    
    def get_collection(self, collection_name):
        """Get a collection from the database"""
        if self.db is None:
            logger.error(f"MongoDB connection not available for collection: {collection_name}")
            raise Exception(f"MongoDB connection not available. Cannot access collection: {collection_name}")
        return self.db[collection_name]
    
    def close(self):
        """Close the database connection"""
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")

# Global database instance
db = Database()
