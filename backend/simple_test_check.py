#!/usr/bin/env python3
"""
Simple test check
"""

try:
    from database import db
    from bson import ObjectId
    
    print("=== Testing Database Connection ===")
    
    # Check tests collection
    tests_collection = db.get_collection('tests')
    test_count = tests_collection.count_documents({})
    print(f"Total tests in database: {test_count}")
    
    if test_count > 0:
        # Get first test
        first_test = tests_collection.find_one()
        if first_test:
            test_id = str(first_test['_id'])
            print(f"First test ID: {test_id}")
            print(f"First test title: {first_test.get('title', 'No title')}")
            print(f"Questions count: {len(first_test.get('questions', []))}")
            
            # Test the get_test_for_student method
            print("\n=== Testing get_test_for_student method ===")
            from models.test import Test
            test_model = Test(tests_collection)
            student_test = test_model.get_test_for_student(test_id)
            
            if student_test:
                print("✅ Student test retrieved successfully")
                print(f"Test title: {student_test.get('title')}")
                print(f"Questions: {len(student_test.get('questions', []))}")
                # Check if correct answers are removed
                for i, q in enumerate(student_test.get('questions', [])):
                    if 'correct_answer' in q:
                        print(f"❌ Question {i+1} still has correct_answer")
                    else:
                        print(f"✅ Question {i+1} correct_answer removed")
            else:
                print("❌ Failed to get student test")
    else:
        print("❌ No tests found in database")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
