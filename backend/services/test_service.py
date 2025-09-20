"""
Test Service for Manual Question Creation and Answer Evaluation
Uses SBERT model for semantic answer matching with MongoDB integration
"""

import os
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
import logging
from models.test import Test
from models.test_result import TestResult
from database import db

logger = logging.getLogger(__name__)

class TestService:
    def __init__(self):
        self.test_model = Test(db.get_collection('tests'))
        self.result_model = TestResult(db.get_collection('test_results'))
        self.sbert_model = None
        # Lazy load SBERT model when needed
    
    def _load_sbert_model(self):
        """Load SBERT model for semantic similarity (lazy loading)"""
        if self.sbert_model is not None:
            return
            
        try:
            logger.info("Loading SBERT model...")
            from sentence_transformers import SentenceTransformer
            import numpy as np
            from sklearn.metrics.pairwise import cosine_similarity
            
            # Using a lightweight model for faster loading
            self.sbert_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("SBERT model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading SBERT model: {e}")
            self.sbert_model = None
    
    def create_test(self, test_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new test with manual questions"""
        try:
            # Use the test model to create test in MongoDB
            result = self.test_model.create_test(test_data)
            return result
            
        except Exception as e:
            logger.error(f"Error creating test: {e}")
            return {
                'success': False,
                'message': f'Error creating test: {str(e)}'
            }
    
    def get_test(self, test_id: str) -> Dict[str, Any]:
        """Get a specific test by ID"""
        try:
            test = self.test_model.get_test_by_id(test_id)
            if test:
                return {
                    'success': True,
                    'test': test
                }
            else:
                return {
                    'success': False,
                    'message': 'Test not found'
                }
        except Exception as e:
            logger.error(f"Error getting test: {e}")
            return {
                'success': False,
                'message': f'Error getting test: {str(e)}'
            }
    
    def get_test_for_student(self, test_id: str) -> Dict[str, Any]:
        """Get test for student (without correct answers)"""
        try:
            logger.info(f"TestService: Getting test for student with ID: {test_id}")
            logger.info(f"TestService: Test ID type: {type(test_id)}")
            
            test = self.test_model.get_test_for_student(test_id)
            logger.info(f"TestService: Test model returned: {test is not None}")
            
            if test:
                logger.info(f"TestService: Test found - Title: {test.get('title', 'No title')}")
                return {
                    'success': True,
                    'test': test
                }
            else:
                logger.warning(f"TestService: Test not found for ID: {test_id}")
                return {
                    'success': False,
                    'message': 'Test not found'
                }
        except Exception as e:
            logger.error(f"TestService: Error getting test for student: {e}")
            import traceback
            logger.error(f"TestService: Traceback: {traceback.format_exc()}")
            return {
                'success': False,
                'message': f'Error getting test: {str(e)}'
            }
    
    def get_all_tests(self) -> Dict[str, Any]:
        """Get all active tests"""
        try:
            tests = self.test_model.get_all_tests()
            return {
                'success': True,
                'tests': tests
            }
        except Exception as e:
            logger.error(f"Error getting tests: {e}")
            return {
                'success': False,
                'message': f'Error getting tests: {str(e)}'
            }
    
    def get_tests_by_creator(self, creator_id: str) -> Dict[str, Any]:
        """Get tests created by a specific user"""
        try:
            tests = self.test_model.get_tests_by_creator(creator_id)
            return {
                'success': True,
                'tests': tests
            }
        except Exception as e:
            logger.error(f"Error getting tests by creator: {e}")
            return {
                'success': False,
                'message': f'Error getting tests: {str(e)}'
            }
    
    def submit_test_answers(self, test_id: str, student_data: Dict[str, Any]) -> Dict[str, Any]:
        """Submit test answers and evaluate using SBERT"""
        try:
            # Get the test with correct answers
            test = self.test_model.get_test_by_id(test_id)
            if not test:
                return {
                    'success': False,
                    'message': 'Test not found'
                }
            
            # Evaluate answers
            evaluation_result = self._evaluate_answers(test, student_data['answers'])
            
            if not evaluation_result['success']:
                return evaluation_result
            
            # Prepare result data
            result_data = {
                'test_id': test_id,
                'student_id': student_data.get('student_id', ''),
                'student_name': student_data.get('student_name', ''),
                'student_email': student_data.get('student_email', ''),
                'answers': student_data['answers'],
                'evaluation': evaluation_result['evaluation'],
                'total_score': evaluation_result['total_score'],
                'max_score': evaluation_result['max_score'],
                'percentage': evaluation_result['percentage'],
                'time_taken_minutes': student_data.get('time_taken_minutes', 0)
            }
            
            # Save result to MongoDB
            result = self.result_model.create_test_result(result_data)
            
            if result['success']:
                return {
                    'success': True,
                    'result': result['result'],
                    'message': 'Test submitted successfully'
                }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Error submitting test answers: {e}")
            return {
                'success': False,
                'message': f'Error submitting test: {str(e)}'
            }
    
    def _evaluate_answers(self, test: Dict[str, Any], student_answers: Dict[str, str]) -> Dict[str, Any]:
        """Evaluate student answers using SBERT"""
        try:
            # Load SBERT model if not already loaded
            self._load_sbert_model()
            
            if not self.sbert_model:
                logger.warning("SBERT model not available, using simple text matching")
                return self._evaluate_with_simple_matching(test, student_answers)
            
            question_results = []
            total_score = 0.0
            max_score = 0.0
            
            for question in test['questions']:
                question_id = question['id']
                max_marks = question.get('marks', 1)
                q_type = question.get('type', 'short')
                max_score += max_marks

                # Read student answer (string or index-as-string)
                student_answer_raw = student_answers.get(question_id, '')
                student_answer = student_answer_raw.strip() if isinstance(student_answer_raw, str) else student_answer_raw

                # Default result scaffold
                base_result = {
                    'question_id': question_id,
                    'question_text': question['question'],
                    'max_marks': max_marks,
                }

                # MCQ grading by option index
                if q_type == 'mcq':
                    correct_index = int(question.get('correct_option', 0))
                    # student_answer for MCQ expected as string index ('0','1','2','3')
                    try:
                        student_index = int(student_answer)
                    except Exception:
                        student_index = -1

                    is_correct = (student_index == correct_index)
                    earned_marks = max_marks if is_correct else 0.0
                    total_score += earned_marks

                    # Prepare display answers
                    options = question.get('options', [])
                    correct_text = options[correct_index] if 0 <= correct_index < len(options) else ''
                    student_text = options[student_index] if 0 <= student_index < len(options) else ''

                    question_results.append({
                        **base_result,
                        'correct_answer': correct_text,
                        'student_answer': student_text,
                        'similarity_score': 1.0 if is_correct else 0.0,
                        'earned_marks': earned_marks,
                        'is_correct': is_correct
                    })
                    continue

                # Subjective: SBERT/text matching
                correct_answer = question.get('correct_answer', '')
                if not isinstance(student_answer, str) or not student_answer.strip():
                    question_results.append({
                        **base_result,
                        'correct_answer': correct_answer,
                        'student_answer': student_answer if isinstance(student_answer, str) else '',
                        'similarity_score': 0.0,
                        'earned_marks': 0.0,
                        'is_correct': False
                    })
                    continue

                similarity = self._calculate_similarity(correct_answer, student_answer)
                earned_marks = self._similarity_to_marks(similarity, max_marks)
                total_score += earned_marks

                question_results.append({
                    **base_result,
                    'correct_answer': correct_answer,
                    'student_answer': student_answer,
                    'similarity_score': similarity,
                    'earned_marks': earned_marks,
                    'is_correct': similarity >= 0.6
                })
            
            percentage = (total_score / max_score * 100) if max_score > 0 else 0
            
            return {
                'success': True,
                'evaluation': {
                    'question_results': question_results
                },
                'total_score': total_score,
                'max_score': max_score,
                'percentage': percentage
            }
            
        except Exception as e:
            logger.error(f"Error evaluating answers: {e}")
            return {
                'success': False,
                'message': f'Error evaluating answers: {str(e)}'
            }
    
    def _evaluate_with_simple_matching(self, test: Dict[str, Any], student_answers: Dict[str, str]) -> Dict[str, Any]:
        """Fallback evaluation using simple text matching"""
        question_results = []
        total_score = 0.0
        max_score = 0.0
        
        for question in test['questions']:
            question_id = question['id']
            correct_answer = question['correct_answer']
            max_marks = question['marks']
            student_answer = student_answers.get(question_id, '').strip()
            
            max_score += max_marks
            
            if not student_answer:
                earned_marks = 0.0
                similarity = 0.0
            else:
                # Simple text matching
                correct_lower = correct_answer.lower().strip()
                student_lower = student_answer.lower().strip()
                
                if correct_lower == student_lower:
                    similarity = 1.0
                    earned_marks = max_marks
                elif correct_lower in student_lower or student_lower in correct_lower:
                    similarity = 0.7
                    earned_marks = max_marks * 0.7
                else:
                    similarity = 0.0
                    earned_marks = 0.0
            
            total_score += earned_marks
            
            question_results.append({
                'question_id': question_id,
                'question_text': question['question'],
                'correct_answer': correct_answer,
                'student_answer': student_answer,
                'similarity_score': similarity,
                'max_marks': max_marks,
                'earned_marks': earned_marks,
                'is_correct': similarity >= 0.6
            })
        
        percentage = (total_score / max_score * 100) if max_score > 0 else 0
        
        return {
            'success': True,
            'evaluation': {
                'question_results': question_results
            },
            'total_score': total_score,
            'max_score': max_score,
            'percentage': percentage
        }
    
    def _calculate_similarity(self, correct_answer: str, student_answer: str) -> float:
        """Calculate semantic similarity using SBERT"""
        # Load SBERT model if not already loaded
        self._load_sbert_model()
        
        try:
            if not self.sbert_model or not student_answer.strip():
                return 0.0
            
            # Encode both answers
            embeddings = self.sbert_model.encode([correct_answer, student_answer])
            
            # Calculate cosine similarity
            from sklearn.metrics.pairwise import cosine_similarity
            similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
            
            return float(similarity)
            
        except Exception as e:
            logger.error(f"Error calculating similarity: {e}")
            return 0.0
    
    def _similarity_to_marks(self, similarity: float, max_marks: int) -> float:
        """Convert similarity score to marks with improved scoring"""
        if similarity >= 0.9:
            return max_marks  # Excellent match (90%+)
        elif similarity >= 0.8:
            return max_marks * 0.9  # Very good match (80-89%)
        elif similarity >= 0.7:
            return max_marks * 0.8  # Good match (70-79%)
        elif similarity >= 0.6:
            return max_marks * 0.6  # Acceptable match (60-69%)
        elif similarity >= 0.5:
            return max_marks * 0.4  # Partial match (50-59%)
        elif similarity >= 0.3:
            return max_marks * 0.2  # Weak match (30-49%)
        else:
            return 0.0  # No match (<30%)
    
    def get_test_results(self, test_id: str) -> Dict[str, Any]:
        """Get all results for a specific test"""
        try:
            results = self.result_model.get_results_by_test(test_id)
            return {
                'success': True,
                'results': results
            }
        except Exception as e:
            logger.error(f"Error getting test results: {e}")
            return {
                'success': False,
                'message': f'Error getting results: {str(e)}'
            }
    
    def get_student_results(self, student_id: str) -> Dict[str, Any]:
        """Get all results for a specific student"""
        try:
            results = self.result_model.get_results_by_student(student_id)
            return {
                'success': True,
                'results': results
            }
        except Exception as e:
            logger.error(f"Error getting student results: {e}")
            return {
                'success': False,
                'message': f'Error getting results: {str(e)}'
            }
    
    def get_all_results(self) -> Dict[str, Any]:
        """Get all test results"""
        try:
            results = self.result_model.get_all_results()
            return {
                'success': True,
                'results': results
            }
        except Exception as e:
            logger.error(f"Error getting all results: {e}")
            return {
                'success': False,
                'message': f'Error getting results: {str(e)}'
            }
    
    def get_test_statistics(self, test_id: str) -> Dict[str, Any]:
        """Get statistics for a test"""
        try:
            stats = self.result_model.get_test_statistics(test_id)
            return {
                'success': True,
                'statistics': stats
            }
        except Exception as e:
            logger.error(f"Error getting test statistics: {e}")
            return {
                'success': False,
                'message': f'Error getting statistics: {str(e)}'
            }
    
    def get_student_statistics(self, student_id: str) -> Dict[str, Any]:
        """Get statistics for a student"""
        try:
            stats = self.result_model.get_student_statistics(student_id)
            return {
                'success': True,
                'statistics': stats
            }
        except Exception as e:
            logger.error(f"Error getting student statistics: {e}")
            return {
                'success': False,
                'message': f'Error getting statistics: {str(e)}'
            }
