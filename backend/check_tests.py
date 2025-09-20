#!/usr/bin/env python3
"""
Check tests in database
"""

import logging
from database import db
from bson import ObjectId

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_tests_in_db():
    try:
        tests_collection = db.get_collection('tests')
        test_count = tests_collection.count_documents({})
        print(f"Tests count: {test_count}\n")

        print("All tests:")
        for test in tests_collection.find():
            test_id_str = str(test.get('_id', 'N/A'))
            print(f"  - {test.get('title', 'N/A')} - ID: {test_id_str}")
            print(f"    Questions: {len(test.get('questions', []))}")
            print(f"    Created by: {test.get('created_by', 'N/A')}")
            print(f"    Active: {test.get('is_active', 'N/A')}")
            print()

    except Exception as e:
        logger.error(f"Error checking tests: {e}")

if __name__ == "__main__":
    check_tests_in_db()
