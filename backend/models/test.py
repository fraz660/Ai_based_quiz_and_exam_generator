"""
Test Model for MongoDB
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)

class Test:
    def __init__(self, db_collection):
        self.collection = db_collection
    
    def create_test(self, test_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new test"""
        try:
            # Generate question IDs
            questions = []
            for i, question in enumerate(test_data['questions']):
                question_doc = {
                    'id': f'q_{i+1}',
                    'question': question['question'],
                    'correct_answer': question.get('correct_answer', ''),
                    'marks': question.get('marks', 1),
                    'type': question.get('type', 'short')
                }
                # Include MCQ-specific fields if present
                if question_doc['type'] == 'mcq':
                    # options expected as array of strings
                    question_doc['options'] = question.get('options', [])
                    question_doc['correct_option'] = int(question.get('correct_option', 0))
                questions.append(question_doc)
            
            # Calculate total marks
            total_marks = sum(q['marks'] for q in questions)
            
            test_doc = {
                'title': test_data['title'],
                'description': test_data.get('description', ''),
                'subject': test_data.get('subject', ''),
                'duration_minutes': test_data['duration_minutes'],
                'questions': questions,
                'total_marks': total_marks,
                'created_by': test_data['created_by'],  # User ID
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow(),
                'is_active': True,
                'settings': {
                    'allow_retake': test_data.get('allow_retake', False),
                    'show_immediate_results': test_data.get('show_immediate_results', True),
                    'randomize_questions': test_data.get('randomize_questions', False)
                }
            }
            
            result = self.collection.insert_one(test_doc)
            
            if result.inserted_id:
                test_doc['_id'] = str(result.inserted_id)
                return {
                    'success': True,
                    'test_id': str(result.inserted_id),
                    'test': test_doc,
                    'message': 'Test created successfully'
                }
            else:
                return {
                    'success': False,
                    'message': 'Failed to create test'
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'Error creating test: {str(e)}'
            }
    
    def get_test_by_id(self, test_id: str) -> Optional[Dict[str, Any]]:
        """Get test by ID"""
        try:
            test = self.collection.find_one({'_id': ObjectId(test_id), 'is_active': True})
            if test:
                test['_id'] = str(test['_id'])
            return test
        except Exception as e:
            logger.error(f"Error getting test by ID: {e}")
            return None
    
    def get_all_tests(self) -> List[Dict[str, Any]]:
        """Get all active tests"""
        try:
            tests = list(self.collection.find({'is_active': True}).sort('created_at', -1))
            for test in tests:
                test['_id'] = str(test['_id'])
            return tests
        except Exception as e:
            logger.error(f"Error getting all tests: {e}")
            return []
    
    def get_tests_by_creator(self, creator_id: str) -> List[Dict[str, Any]]:
        """Get tests created by a specific user"""
        try:
            tests = list(self.collection.find({
                'created_by': creator_id, 
                'is_active': True
            }).sort('created_at', -1))
            for test in tests:
                test['_id'] = str(test['_id'])
            return tests
        except Exception as e:
            logger.error(f"Error getting tests by creator: {e}")
            return []
    
    def get_tests_by_subject(self, subject: str) -> List[Dict[str, Any]]:
        """Get tests by subject"""
        try:
            tests = list(self.collection.find({
                'subject': subject, 
                'is_active': True
            }).sort('created_at', -1))
            for test in tests:
                test['_id'] = str(test['_id'])
            return tests
        except Exception as e:
            logger.error(f"Error getting tests by subject: {e}")
            return []
    
    def update_test(self, test_id: str, update_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update test"""
        try:
            update_data['updated_at'] = datetime.utcnow()
            
            result = self.collection.update_one(
                {'_id': ObjectId(test_id)},
                {'$set': update_data}
            )
            
            if result.modified_count > 0:
                return {
                    'success': True,
                    'message': 'Test updated successfully'
                }
            else:
                return {
                    'success': False,
                    'message': 'Test not found or no changes made'
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'Error updating test: {str(e)}'
            }
    
    def delete_test(self, test_id: str) -> Dict[str, Any]:
        """Soft delete test"""
        try:
            result = self.collection.update_one(
                {'_id': ObjectId(test_id)},
                {'$set': {'is_active': False, 'updated_at': datetime.utcnow()}}
            )
            
            if result.modified_count > 0:
                return {
                    'success': True,
                    'message': 'Test deleted successfully'
                }
            else:
                return {
                    'success': False,
                    'message': 'Test not found'
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'Error deleting test: {str(e)}'
            }
    
    def get_test_for_student(self, test_id: str) -> Optional[Dict[str, Any]]:
        """Get test for student (without correct answers)"""
        try:
            logger.info(f"TestModel: Getting test for student with ID: {test_id}")
            logger.info(f"TestModel: Test ID type: {type(test_id)}")
            
            # Convert string to ObjectId
            try:
                object_id = ObjectId(test_id)
                logger.info(f"TestModel: Converted to ObjectId: {object_id}")
            except Exception as e:
                logger.error(f"TestModel: Invalid ObjectId format: {e}")
                return None
            
            test = self.collection.find_one({'_id': object_id, 'is_active': True})
            logger.info(f"TestModel: Database query result: {test is not None}")
            
            if test:
                logger.info(f"TestModel: Test found - Title: {test.get('title', 'No title')}")
                test['_id'] = str(test['_id'])
                
                # Remove correct answers for students
                for question in test['questions']:
                    if 'correct_answer' in question:
                        del question['correct_answer']
                
                logger.info(f"TestModel: Correct answers removed, returning test")
                return test
            else:
                logger.warning(f"TestModel: No test found with ID: {test_id}")
                return None
        except Exception as e:
            logger.error(f"TestModel: Error getting test for student: {e}")
            import traceback
            logger.error(f"TestModel: Traceback: {traceback.format_exc()}")
            return None
