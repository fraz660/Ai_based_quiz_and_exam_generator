"""
Authentication Service
"""

import logging
from datetime import datetime, timedelta
from flask_jwt_extended import create_access_token, create_refresh_token, decode_token
from models.user import User
from database import db

logger = logging.getLogger(__name__)

class AuthService:
    def __init__(self):
        self.user_model = User(db.get_collection('users'))
    
    def register_user(self, user_data: dict) -> dict:
        """Register a new user"""
        try:
            # Check if user already exists
            existing_user = self.user_model.get_user_by_email(user_data['email'])
            if existing_user:
                return {
                    'success': False,
                    'message': 'User with this email already exists'
                }
            
            # Create user
            result = self.user_model.create_user(user_data)
            
            if result['success']:
                # Generate JWT tokens
                user = result['user']
                try:
                    access_token = create_access_token(
                        identity=user['_id'],
                        expires_delta=timedelta(hours=24)
                    )
                    refresh_token = create_refresh_token(
                        identity=user['_id'],
                        expires_delta=timedelta(days=30)
                    )
                    
                    return {
                        'success': True,
                        'message': 'User registered successfully',
                        'user': user,
                        'access_token': access_token,
                        'refresh_token': refresh_token
                    }
                except Exception as jwt_error:
                    logger.warning(f"JWT token creation failed: {jwt_error}")
                    return {
                        'success': True,
                        'message': 'User registered successfully',
                        'user': user,
                        'access_token': None,
                        'refresh_token': None
                    }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Error in register_user: {e}")
            return {
                'success': False,
                'message': f'Registration failed: {str(e)}'
            }
    
    def login_user(self, email: str, password: str) -> dict:
        """Login user"""
        try:
            # Authenticate user
            result = self.user_model.authenticate_user(email, password)
            
            if result['success']:
                user = result['user']
                
                # Generate JWT tokens
                try:
                    access_token = create_access_token(
                        identity=user['_id'],
                        expires_delta=timedelta(hours=24)
                    )
                    refresh_token = create_refresh_token(
                        identity=user['_id'],
                        expires_delta=timedelta(days=30)
                    )
                    
                    return {
                        'success': True,
                        'message': 'Login successful',
                        'user': user,
                        'access_token': access_token,
                        'refresh_token': refresh_token
                    }
                except Exception as jwt_error:
                    logger.warning(f"JWT token creation failed: {jwt_error}")
                    return {
                        'success': True,
                        'message': 'Login successful',
                        'user': user,
                        'access_token': None,
                        'refresh_token': None
                    }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Error in login_user: {e}")
            return {
                'success': False,
                'message': f'Login failed: {str(e)}'
            }
    
    def get_user_profile(self, user_id: str) -> dict:
        """Get user profile"""
        try:
            user = self.user_model.get_user_by_id(user_id)
            if user:
                return {
                    'success': True,
                    'user': user
                }
            else:
                return {
                    'success': False,
                    'message': 'User not found'
                }
        except Exception as e:
            logger.error(f"Error in get_user_profile: {e}")
            return {
                'success': False,
                'message': f'Error getting profile: {str(e)}'
            }
    
    def update_user_profile(self, user_id: str, profile_data: dict) -> dict:
        """Update user profile"""
        try:
            result = self.user_model.update_user_profile(user_id, profile_data)
            return result
        except Exception as e:
            logger.error(f"Error in update_user_profile: {e}")
            return {
                'success': False,
                'message': f'Error updating profile: {str(e)}'
            }
    
    def get_all_teachers(self) -> dict:
        """Get all teachers"""
        try:
            teachers = self.user_model.get_all_teachers()
            return {
                'success': True,
                'teachers': teachers
            }
        except Exception as e:
            logger.error(f"Error in get_all_teachers: {e}")
            return {
                'success': False,
                'message': f'Error getting teachers: {str(e)}'
            }
    
    def get_all_students(self) -> dict:
        """Get all students"""
        try:
            students = self.user_model.get_all_students()
            return {
                'success': True,
                'students': students
            }
        except Exception as e:
            logger.error(f"Error in get_all_students: {e}")
            return {
                'success': False,
                'message': f'Error getting students: {str(e)}'
            }
    
    def verify_token(self, token: str) -> dict:
        """Verify JWT token"""
        try:
            decoded = decode_token(token)
            user_id = decoded['sub']
            
            user = self.user_model.get_user_by_id(user_id)
            if user:
                return {
                    'success': True,
                    'user': user
                }
            else:
                return {
                    'success': False,
                    'message': 'User not found'
                }
        except Exception as e:
            logger.error(f"Error in verify_token: {e}")
            return {
                'success': False,
                'message': f'Token verification failed: {str(e)}'
            }
