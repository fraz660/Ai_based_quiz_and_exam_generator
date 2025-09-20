"""
Test Result Model for MongoDB
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)

class TestResult:
    def __init__(self, db_collection):
        self.collection = db_collection
    
    def create_test_result(self, result_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new test result"""
        try:
            result_doc = {
                'test_id': result_data['test_id'],
                'student_id': result_data['student_id'],
                'student_name': result_data['student_name'],
                'student_email': result_data.get('student_email', ''),
                'answers': result_data['answers'],
                'evaluation': result_data['evaluation'],
                'total_score': result_data['total_score'],
                'max_score': result_data['max_score'],
                'percentage': result_data['percentage'],
                'submitted_at': datetime.utcnow(),
                'time_taken_minutes': result_data.get('time_taken_minutes', 0),
                'status': 'completed'
            }
            
            result = self.collection.insert_one(result_doc)
            
            if result.inserted_id:
                result_doc['_id'] = str(result.inserted_id)
                return {
                    'success': True,
                    'result_id': str(result.inserted_id),
                    'result': result_doc,
                    'message': 'Test result saved successfully'
                }
            else:
                return {
                    'success': False,
                    'message': 'Failed to save test result'
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'Error saving test result: {str(e)}'
            }
    
    def get_result_by_id(self, result_id: str) -> Optional[Dict[str, Any]]:
        """Get test result by ID"""
        try:
            result = self.collection.find_one({'_id': ObjectId(result_id)})
            if result:
                result['_id'] = str(result['_id'])
            return result
        except Exception as e:
            logger.error(f"Error getting result by ID: {e}")
            return None
    
    def get_results_by_test(self, test_id: str) -> List[Dict[str, Any]]:
        """Get all results for a specific test"""
        try:
            results = list(self.collection.find({'test_id': test_id}).sort('submitted_at', -1))
            for result in results:
                result['_id'] = str(result['_id'])
            return results
        except Exception as e:
            logger.error(f"Error getting results by test: {e}")
            return []
    
    def get_results_by_student(self, student_id: str) -> List[Dict[str, Any]]:
        """Get all results for a specific student"""
        try:
            results = list(self.collection.find({'student_id': student_id}).sort('submitted_at', -1))
            for result in results:
                result['_id'] = str(result['_id'])
            return results
        except Exception as e:
            logger.error(f"Error getting results by student: {e}")
            return []
    
    def get_all_results(self) -> List[Dict[str, Any]]:
        """Get all test results"""
        try:
            results = list(self.collection.find().sort('submitted_at', -1))
            for result in results:
                result['_id'] = str(result['_id'])
            return results
        except Exception as e:
            logger.error(f"Error getting all results: {e}")
            return []
    
    def get_student_result_for_test(self, test_id: str, student_id: str) -> Optional[Dict[str, Any]]:
        """Get specific student's result for a test"""
        try:
            result = self.collection.find_one({
                'test_id': test_id,
                'student_id': student_id
            })
            if result:
                result['_id'] = str(result['_id'])
            return result
        except Exception as e:
            logger.error(f"Error getting student result for test: {e}")
            return None
    
    def get_test_statistics(self, test_id: str) -> Dict[str, Any]:
        """Get statistics for a test"""
        try:
            pipeline = [
                {'$match': {'test_id': test_id}},
                {'$group': {
                    '_id': None,
                    'total_attempts': {'$sum': 1},
                    'average_score': {'$avg': '$percentage'},
                    'highest_score': {'$max': '$percentage'},
                    'lowest_score': {'$min': '$percentage'},
                    'passing_count': {
                        '$sum': {
                            '$cond': [{'$gte': ['$percentage', 60]}, 1, 0]
                        }
                    }
                }}
            ]
            
            stats = list(self.collection.aggregate(pipeline))
            
            if stats:
                stat = stats[0]
                return {
                    'total_attempts': stat.get('total_attempts', 0),
                    'average_score': round(stat.get('average_score', 0), 2),
                    'highest_score': stat.get('highest_score', 0),
                    'lowest_score': stat.get('lowest_score', 0),
                    'passing_count': stat.get('passing_count', 0),
                    'passing_rate': round((stat.get('passing_count', 0) / stat.get('total_attempts', 1)) * 100, 2)
                }
            else:
                return {
                    'total_attempts': 0,
                    'average_score': 0,
                    'highest_score': 0,
                    'lowest_score': 0,
                    'passing_count': 0,
                    'passing_rate': 0
                }
                
        except Exception as e:
            logger.error(f"Error getting test statistics: {e}")
            return {
                'total_attempts': 0,
                'average_score': 0,
                'highest_score': 0,
                'lowest_score': 0,
                'passing_count': 0,
                'passing_rate': 0
            }
    
    def get_student_statistics(self, student_id: str) -> Dict[str, Any]:
        """Get statistics for a student"""
        try:
            pipeline = [
                {'$match': {'student_id': student_id}},
                {'$group': {
                    '_id': None,
                    'total_tests': {'$sum': 1},
                    'average_score': {'$avg': '$percentage'},
                    'highest_score': {'$max': '$percentage'},
                    'lowest_score': {'$min': '$percentage'},
                    'passing_count': {
                        '$sum': {
                            '$cond': [{'$gte': ['$percentage', 60]}, 1, 0]
                        }
                    }
                }}
            ]
            
            stats = list(self.collection.aggregate(pipeline))
            
            if stats:
                stat = stats[0]
                return {
                    'total_tests': stat.get('total_tests', 0),
                    'average_score': round(stat.get('average_score', 0), 2),
                    'highest_score': stat.get('highest_score', 0),
                    'lowest_score': stat.get('lowest_score', 0),
                    'passing_count': stat.get('passing_count', 0),
                    'passing_rate': round((stat.get('passing_count', 0) / stat.get('total_tests', 1)) * 100, 2)
                }
            else:
                return {
                    'total_tests': 0,
                    'average_score': 0,
                    'highest_score': 0,
                    'lowest_score': 0,
                    'passing_count': 0,
                    'passing_rate': 0
                }
                
        except Exception as e:
            logger.error(f"Error getting student statistics: {e}")
            return {
                'total_tests': 0,
                'average_score': 0,
                'highest_score': 0,
                'lowest_score': 0,
                'passing_count': 0,
                'passing_rate': 0
            }
