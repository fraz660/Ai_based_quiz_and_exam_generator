"""
User Model for MongoDB
"""

from datetime import datetime
from typing import Optional, Dict, Any
import bcrypt
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)

class User:
    def __init__(self, db_collection):
        self.collection = db_collection
    
    def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new user"""
        try:
            # Hash the password
            hashed_password = bcrypt.hashpw(
                user_data['password'].encode('utf-8'), 
                bcrypt.gensalt()
            ).decode('utf-8')
            
            user_doc = {
                'username': user_data['username'],
                'email': user_data['email'],
                'password': hashed_password,
                'role': user_data.get('role', 'student'),  # student or teacher
                'full_name': user_data.get('full_name', ''),
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow(),
                'is_active': True,
                'profile': {
                    'institution': user_data.get('institution', ''),
                    'department': user_data.get('department', ''),
                    'phone': user_data.get('phone', ''),
                    'avatar': user_data.get('avatar', '')
                }
            }
            
            # Insert into MongoDB
            result = self.collection.insert_one(user_doc)
            if result.inserted_id:
                user_doc['_id'] = str(result.inserted_id)
            
            # Remove password from response
            del user_doc['password']
            return {
                'success': True,
                'user': user_doc,
                'message': 'User created successfully'
            }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'Error creating user: {str(e)}'
            }
    
    def authenticate_user(self, email: str, password: str) -> Dict[str, Any]:
        """Authenticate user login"""
        try:
            # Find user in MongoDB
            user = self.collection.find_one({'email': email, 'is_active': True})
            
            if not user:
                return {
                    'success': False,
                    'message': 'Invalid email or password'
                }
            
            # Check password
            if bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
                # Remove password from response
                user['_id'] = str(user['_id'])
                del user['password']
                
                return {
                    'success': True,
                    'user': user,
                    'message': 'Login successful'
                }
            else:
                return {
                    'success': False,
                    'message': 'Invalid email or password'
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'Error authenticating user: {str(e)}'
            }
    
    def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        try:
            user = self.collection.find_one({'_id': ObjectId(user_id), 'is_active': True})
            if user:
                user['_id'] = str(user['_id'])
                if 'password' in user:
                    del user['password']
            return user
        except Exception as e:
            logger.error(f"Error getting user by ID: {e}")
            return None
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email"""
        try:
            user = self.collection.find_one({'email': email, 'is_active': True})
            if user:
                user['_id'] = str(user['_id'])
                if 'password' in user:
                    del user['password']
            return user
        except Exception as e:
            logger.error(f"Error getting user by email: {e}")
            return None
    
    def update_user_profile(self, user_id: str, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update user profile"""
        try:
            update_data = {
                'updated_at': datetime.utcnow()
            }
            
            # Update profile fields
            if 'full_name' in profile_data:
                update_data['full_name'] = profile_data['full_name']
            if 'institution' in profile_data:
                update_data['profile.institution'] = profile_data['institution']
            if 'department' in profile_data:
                update_data['profile.department'] = profile_data['department']
            if 'phone' in profile_data:
                update_data['profile.phone'] = profile_data['phone']
            if 'avatar' in profile_data:
                update_data['profile.avatar'] = profile_data['avatar']
            
            result = self.collection.update_one(
                {'_id': ObjectId(user_id)},
                {'$set': update_data}
            )
            
            if result.modified_count > 0:
                return {
                    'success': True,
                    'message': 'Profile updated successfully'
                }
            else:
                return {
                    'success': False,
                    'message': 'No changes made to profile'
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'Error updating profile: {str(e)}'
            }
    
    def get_all_teachers(self) -> list:
        """Get all teachers"""
        try:
            teachers = list(self.collection.find({'role': 'teacher', 'is_active': True}))
            for teacher in teachers:
                teacher['_id'] = str(teacher['_id'])
                if 'password' in teacher:
                    del teacher['password']
            return teachers
        except Exception as e:
            logger.error(f"Error getting teachers: {e}")
            return []
    
    def get_all_students(self) -> list:
        """Get all students"""
        try:
            students = list(self.collection.find({'role': 'student', 'is_active': True}))
            for student in students:
                student['_id'] = str(student['_id'])
                if 'password' in student:
                    del student['password']
            return students
        except Exception as e:
            logger.error(f"Error getting students: {e}")
            return []
