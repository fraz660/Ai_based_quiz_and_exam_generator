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
    
    def _ensure_data_directory(self):
        """Create data directory if it doesn't exist (legacy method)"""
        # This method is kept for backward compatibility but not used with MongoDB
        pass
    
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
            test_id = str(uuid.uuid4())
            test = {
                "id": test_id,
                "title": test_data.get("title", ""),
                "description": test_data.get("description", ""),
                "subject": test_data.get("subject", ""),
                "total_marks": test_data.get("total_marks", 0),
                "duration_minutes": test_data.get("duration_minutes", 60),
                "questions": test_data.get("questions", []),
                "created_at": datetime.now().isoformat(),
                "created_by": test_data.get("created_by", "admin"),
                "is_active": True
            }
            
            # Save test to file
            tests = self._load_tests()
            tests.append(test)
            self._save_tests(tests)
            
            logger.info(f"Test created successfully: {test_id}")
            return {"success": True, "test_id": test_id, "test": test}
            
        except Exception as e:
            logger.error(f"Error creating test: {e}")
            return {"success": False, "error": str(e)}
    
    def get_test(self, test_id: str) -> Dict[str, Any]:
        """Get a specific test by ID"""
        try:
            tests = self._load_tests()
            for test in tests:
                if test["id"] == test_id and test.get("is_active", True):
                    return {"success": True, "test": test}
            
            return {"success": False, "error": "Test not found"}
            
        except Exception as e:
            logger.error(f"Error getting test: {e}")
            return {"success": False, "error": str(e)}
    
    def get_all_tests(self) -> Dict[str, Any]:
        """Get all active tests"""
        try:
            tests = self._load_tests()
            active_tests = [test for test in tests if test.get("is_active", True)]
            return {"success": True, "tests": active_tests}
            
        except Exception as e:
            logger.error(f"Error getting tests: {e}")
            return {"success": False, "error": str(e)}
    
    def submit_test_answers(self, test_id: str, student_answers: Dict[str, Any]) -> Dict[str, Any]:
        """Submit student answers and evaluate using SBERT"""
        try:
            # Get the test
            test_result = self.get_test(test_id)
            if not test_result["success"]:
                return test_result
            
            test = test_result["test"]
            student_id = student_answers.get("student_id", "anonymous")
            student_name = student_answers.get("student_name", "Anonymous")
            answers = student_answers.get("answers", {})
            
            # Evaluate answers
            evaluation_result = self._evaluate_answers(test["questions"], answers)
            
            # Create result record
            result = {
                "id": str(uuid.uuid4()),
                "test_id": test_id,
                "student_id": student_id,
                "student_name": student_name,
                "answers": answers,
                "evaluation": evaluation_result,
                "total_score": evaluation_result["total_score"],
                "max_score": test["total_marks"],
                "percentage": evaluation_result["percentage"],
                "submitted_at": datetime.now().isoformat()
            }
            
            # Save result
            results = self._load_results()
            results.append(result)
            self._save_results(results)
            
            logger.info(f"Test submitted successfully: {result['id']}")
            return {"success": True, "result": result}
            
        except Exception as e:
            logger.error(f"Error submitting test: {e}")
            return {"success": False, "error": str(e)}
    
    def _evaluate_answers(self, questions: List[Dict], student_answers: Dict) -> Dict[str, Any]:
        """Evaluate student answers using SBERT semantic similarity"""
        try:
            total_score = 0
            max_score = 0
            question_results = []
            
            for question in questions:
                question_id = question["id"]
                correct_answer = question["correct_answer"]
                marks = question.get("marks", 1)
                student_answer = student_answers.get(question_id, "")
                
                max_score += marks
                
                # Calculate similarity score
                similarity_score = self._calculate_similarity(correct_answer, student_answer)
                
                # Convert similarity to marks (threshold-based)
                earned_marks = self._similarity_to_marks(similarity_score, marks)
                total_score += earned_marks
                
                question_result = {
                    "question_id": question_id,
                    "question_text": question["question"],
                    "correct_answer": correct_answer,
                    "student_answer": student_answer,
                    "similarity_score": similarity_score,
                    "max_marks": marks,
                    "earned_marks": earned_marks,
                    "is_correct": similarity_score >= 0.7  # 70% similarity threshold
                }
                
                question_results.append(question_result)
            
            percentage = (total_score / max_score * 100) if max_score > 0 else 0
            
            return {
                "question_results": question_results,
                "total_score": total_score,
                "max_score": max_score,
                "percentage": round(percentage, 2)
            }
            
        except Exception as e:
            logger.error(f"Error evaluating answers: {e}")
            return {"error": str(e)}
    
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
        """Convert similarity score to marks"""
        if similarity >= 0.9:
            return max_marks  # Excellent match
        elif similarity >= 0.8:
            return max_marks * 0.9  # Very good match
        elif similarity >= 0.7:
            return max_marks * 0.8  # Good match
        elif similarity >= 0.6:
            return max_marks * 0.6  # Fair match
        elif similarity >= 0.5:
            return max_marks * 0.4  # Poor match
        else:
            return 0.0  # No match
    
    def get_test_results(self, test_id: str = None) -> Dict[str, Any]:
        """Get test results, optionally filtered by test_id"""
        try:
            results = self._load_results()
            
            if test_id:
                results = [r for r in results if r["test_id"] == test_id]
            
            return {"success": True, "results": results}
            
        except Exception as e:
            logger.error(f"Error getting test results: {e}")
            return {"success": False, "error": str(e)}
    
    def _load_tests(self) -> List[Dict]:
        """Load tests from file"""
        try:
            with open(self.tests_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading tests: {e}")
            return []
    
    def _save_tests(self, tests: List[Dict]):
        """Save tests to file"""
        try:
            with open(self.tests_file, 'w') as f:
                json.dump(tests, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving tests: {e}")
    
    def _load_results(self) -> List[Dict]:
        """Load results from file"""
        try:
            with open(self.results_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading results: {e}")
            return []
    
    def _save_results(self, results: List[Dict]):
        """Save results to file"""
        try:
            with open(self.results_file, 'w') as f:
                json.dump(results, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving results: {e}")
