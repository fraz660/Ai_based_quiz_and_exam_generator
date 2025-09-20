#!/usr/bin/env python3
"""
Test Feature Demo Script
This script demonstrates the new test feature functionality
"""

import requests
import json
import time

# Configuration
BASE_URL = "http://localhost:5000"
API_BASE = f"{BASE_URL}/api"

def test_api_health():
    """Test if the API is running"""
    try:
        response = requests.get(BASE_URL)
        if response.status_code == 200:
            print("✅ API is running successfully!")
            return True
        else:
            print(f"❌ API returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Make sure the backend is running.")
        return False

def create_sample_test():
    """Create a sample test"""
    test_data = {
        "title": "Machine Learning Basics Test",
        "description": "A test to evaluate your understanding of machine learning concepts",
        "subject": "Computer Science",
        "duration_minutes": 15,
        "questions": [
            {
                "question": "What is machine learning?",
                "correct_answer": "Machine learning is a subset of artificial intelligence that enables computers to learn and make decisions from data without being explicitly programmed.",
                "marks": 2
            },
            {
                "question": "What is the difference between supervised and unsupervised learning?",
                "correct_answer": "Supervised learning uses labeled data to train models, while unsupervised learning finds patterns in data without labels.",
                "marks": 3
            },
            {
                "question": "What is overfitting in machine learning?",
                "correct_answer": "Overfitting occurs when a model learns the training data too well, including noise and outliers, leading to poor performance on new data.",
                "marks": 2
            }
        ]
    }
    
    try:
        response = requests.post(f"{API_BASE}/tests", json=test_data)
        if response.status_code == 201:
            result = response.json()
            print("✅ Test created successfully!")
            print(f"   Test ID: {result['test_id']}")
            print(f"   Title: {result['test']['title']}")
            print(f"   Total Marks: {result['test']['total_marks']}")
            return result['test_id']
        else:
            print(f"❌ Failed to create test: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error creating test: {e}")
        return None

def get_all_tests():
    """Get all available tests"""
    try:
        response = requests.get(f"{API_BASE}/tests")
        if response.status_code == 200:
            result = response.json()
            if result['success']:
                tests = result['tests']
                print(f"✅ Found {len(tests)} test(s)")
                for test in tests:
                    print(f"   - {test['title']} (ID: {test['id']})")
                return tests
            else:
                print(f"❌ Failed to get tests: {result.get('error', 'Unknown error')}")
                return []
        else:
            print(f"❌ Failed to get tests: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ Error getting tests: {e}")
        return []

def submit_test_answers(test_id):
    """Submit sample answers for a test"""
    # First, get the test to see the questions
    try:
        response = requests.get(f"{API_BASE}/tests/{test_id}")
        if response.status_code != 200:
            print(f"❌ Failed to get test: {response.status_code}")
            return
        
        test_data = response.json()
        if not test_data['success']:
            print(f"❌ Failed to get test: {test_data.get('error', 'Unknown error')}")
            return
        
        test = test_data['test']
        print(f"\n📝 Test: {test['title']}")
        print(f"   Duration: {test['duration_minutes']} minutes")
        print(f"   Questions: {len(test['questions'])}")
        
        # Create sample answers
        answers = {}
        for i, question in enumerate(test['questions']):
            question_id = question['id']
            # Create a sample answer that should have good similarity
            if "machine learning" in question['question'].lower():
                answers[question_id] = "Machine learning is a branch of AI that allows computers to learn from data automatically."
            elif "supervised" in question['question'].lower():
                answers[question_id] = "Supervised learning uses labeled training data, while unsupervised learning works with unlabeled data."
            elif "overfitting" in question['question'].lower():
                answers[question_id] = "Overfitting happens when a model memorizes training data too well and performs poorly on new data."
            else:
                answers[question_id] = "This is a sample answer for testing purposes."
        
        # Submit answers
        submission_data = {
            "student_id": "demo_student_001",
            "student_name": "Demo Student",
            "answers": answers
        }
        
        print("\n🔄 Submitting answers...")
        response = requests.post(f"{API_BASE}/tests/{test_id}/submit", json=submission_data)
        
        if response.status_code == 200:
            result = response.json()
            if result['success']:
                evaluation = result['result']
                print("✅ Test submitted and evaluated successfully!")
                print(f"   Student: {evaluation['student_name']}")
                print(f"   Score: {evaluation['total_score']}/{evaluation['max_score']}")
                print(f"   Percentage: {evaluation['percentage']}%")
                
                print("\n📊 Detailed Results:")
                for i, q_result in enumerate(evaluation['evaluation']['question_results']):
                    print(f"   Q{i+1}: {q_result['earned_marks']}/{q_result['max_marks']} marks")
                    print(f"      Similarity: {q_result['similarity_score']:.2f} ({q_result['similarity_score']*100:.1f}%)")
                    print(f"      Correct: {'✅' if q_result['is_correct'] else '❌'}")
                    print()
            else:
                print(f"❌ Failed to submit test: {result.get('error', 'Unknown error')}")
        else:
            print(f"❌ Failed to submit test: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error submitting test: {e}")

def main():
    """Main demo function"""
    print("🧪 Test Feature Demo")
    print("=" * 50)
    
    # Test API health
    if not test_api_health():
        return
    
    print("\n1. Creating a sample test...")
    test_id = create_sample_test()
    
    if not test_id:
        print("❌ Cannot proceed without a test. Exiting.")
        return
    
    print("\n2. Getting all tests...")
    tests = get_all_tests()
    
    print("\n3. Submitting sample answers...")
    submit_test_answers(test_id)
    
    print("\n🎉 Demo completed!")
    print("\nYou can now:")
    print("   - Visit http://localhost:3000/admin to create more tests")
    print("   - Visit http://localhost:3000/tests to see available tests")
    print("   - Take tests and see AI-powered evaluation in action!")

if __name__ == "__main__":
    main()
