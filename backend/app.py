from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
import os
import json
import logging
from config import Config
from services.text_extraction import TextExtractionService
from services.gemini_service import GeminiService
from services.ner_service import NERService
from services.question_generator import QuestionGenerator
from services.topic_service import TopicService
from services.test_service import TestService
from services.auth_service import AuthService
from database import db
from utils.file_handlers import allowed_file, save_uploaded_file
from utils.helpers import cleanup_temp_files

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    CORS(app)
    
    # Initialize JWT
    app.config['JWT_SECRET_KEY'] = Config.SECRET_KEY
    jwt = JWTManager(app)
    
    # Initialize app with config
    Config.init_app(app)
    
    return app

app = create_app()

# Initialize services
text_extractor = TextExtractionService()
gemini_service = GeminiService()
ner_service = NERService()
question_generator = QuestionGenerator()
topic_service = TopicService()
test_service = TestService()
auth_service = AuthService()

@app.route('/', methods=['GET'])
def home():
    """Health check endpoint"""
    return jsonify({
        'status': 'success',
        'message': 'AI Quiz & Exam Generator API is running',
        'version': '1.0.0'
    })

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload and text extraction"""
    try:
        # Check if file is present in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        text_input = request.form.get('text', '')
        
        if file.filename == '' and not text_input:
            return jsonify({'error': 'No file selected or text provided'}), 400
        
        extracted_text = text_input
        
        # Process uploaded file if present
        if file and file.filename != '':
            if not allowed_file(file.filename):
                return jsonify({'error': 'File type not supported'}), 400
            
            # Save uploaded file
            file_path = save_uploaded_file(file)
            
            # Extract text from file
            extracted_text += text_extractor.extract_text(file_path)
            
            # Clean up uploaded file
            cleanup_temp_files([file_path])
        
        if not extracted_text.strip():
            return jsonify({'error': 'No text could be extracted from the input'}), 400
        
        return jsonify({
            'status': 'success',
            'extracted_text': extracted_text,
            'message': 'Text extracted successfully'
        })
        
    except Exception as e:
        logger.error(f"Error in upload_file: {str(e)}")
        return jsonify({'error': f'Failed to process upload: {str(e)}'}), 500

@app.route('/api/generate-questions', methods=['POST'])
def generate_questions():
    """Generate exam questions from extracted text"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'error': 'No text provided'}), 400
        
        input_text = data['text']
        
        if not input_text.strip():
            return jsonify({'error': 'Empty text provided'}), 400
        
        # Step 1: Expand text using Gemini
        logger.info("Expanding text using Gemini API...")
        expanded_text = gemini_service.expand_text(input_text)
        
        # Step 2: Extract entities using NER
        logger.info("Extracting entities using NER...")
        entities = ner_service.extract_entities(expanded_text)
        
        # Step 3: Generate questions
        logger.info("Generating questions...")
        questions = question_generator.generate_all_questions(
            expanded_text, entities
        )
        
        # Calculate marks distribution
        total_marks = (
            len(questions['mcq']) * Config.MCQ_MARKS +
            len(questions['short']) * Config.SHORT_MARKS +
            len(questions['long']) * Config.LONG_MARKS
        )
        
        response_data = {
            'status': 'success',
            'questions': questions,
            'entities': entities,
            'marks_distribution': {
                'mcq': len(questions['mcq']) * Config.MCQ_MARKS,
                'short': len(questions['short']) * Config.SHORT_MARKS,
                'long': len(questions['long']) * Config.LONG_MARKS,
                'total': total_marks
            },
            'expanded_text_preview': expanded_text[:500] + '...' if len(expanded_text) > 500 else expanded_text
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error in generate_questions: {str(e)}")
        return jsonify({'error': f'Failed to generate questions: {str(e)}'}), 500

@app.route('/api/admin/generate-questions', methods=['POST'])
def admin_generate_questions():
    """Generate questions for admin panel with custom parameters"""
    try:
        # Handle both JSON and FormData
        if request.content_type and 'multipart/form-data' in request.content_type:
            # FormData from admin panel
            topic = request.form.get('topic', '')
            subject = request.form.get('subject', '')
            difficulty = request.form.get('difficulty', 'medium')
            question_count = int(request.form.get('question_count', 5))
            question_types = json.loads(request.form.get('question_types', '{"mcq": 3, "short": 1, "long": 1}'))
            text_content = request.form.get('text_content', '')
            
            # Handle file upload
            uploaded_file = request.files.get('file')
            file_content = ''
            if uploaded_file:
                file_content = process_uploaded_file(uploaded_file)
        else:
            # Handle both JSON and form data
            if request.is_json:
                data = request.get_json()
                topic = data.get('topic', '')
                subject = data.get('subject', '')
                difficulty = data.get('difficulty', 'medium')
                question_count = data.get('question_count', 5)
                question_types = data.get('question_types', {"mcq": 3, "short": 1, "long": 1})
                text_content = data.get('text_content', '')
                file_content = data.get('file_content', '')
            else:
                # Form data (not multipart)
                topic = request.form.get('topic', '')
                subject = request.form.get('subject', '')
                difficulty = request.form.get('difficulty', 'medium')
                question_count = int(request.form.get('question_count', 5))
                question_types_str = request.form.get('question_types', '{"mcq": 3, "short": 1, "long": 1}')
                if isinstance(question_types_str, str):
                    question_types = json.loads(question_types_str)
                else:
                    question_types = question_types_str
                text_content = request.form.get('text_content', '')
                file_content = ''
        
        # Combine all text sources
        input_text = f"Topic: {topic}\nSubject: {subject}\nDifficulty: {difficulty}\n\n"
        if text_content:
            input_text += f"Content: {text_content}\n\n"
        if file_content:
            input_text += f"File Content: {file_content}\n\n"
        
        if not input_text.strip():
            return jsonify({'success': False, 'message': 'No content provided'}), 400
        
        logger.info(f"Admin generating questions for topic: {topic}")
        
        # Generate questions using existing service
        expanded_text = gemini_service.expand_text(input_text)
        entities = ner_service.extract_entities(expanded_text)
        
        # Generate questions with custom distribution
        questions = question_generator.generate_custom_questions(
            expanded_text, entities, question_count, question_types, difficulty
        )
        
        # Format questions for admin panel
        formatted_questions = []
        for q_type, q_list in questions.items():
            for q in q_list:
                formatted_q = {
                    'question': q['question'],
                    'correct_answer': q['answer'],
                    'marks': q.get('marks', 1),
                    'type': q_type,
                    'options': q.get('options', []),
                    'correct_option': q.get('correct_option', 0)
                }
                formatted_questions.append(formatted_q)
        
        return jsonify({
            'success': True,
            'questions': formatted_questions,
            'message': f'Generated {len(formatted_questions)} questions successfully'
        })
        
    except Exception as e:
        logger.error(f"Error in admin question generation: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

def process_uploaded_file(file):
    """Process uploaded file and extract text content"""
    try:
        filename = file.filename.lower()
        
        if filename.endswith('.txt'):
            return file.read().decode('utf-8')
        elif filename.endswith('.pdf'):
            # For PDF processing, you might need additional libraries
            return "PDF content extraction not implemented yet"
        elif filename.endswith(('.docx', '.doc')):
            # For DOCX processing
            return "DOCX content extraction not implemented yet"
        else:
            return "Unsupported file type"
    except Exception as e:
        logger.error(f"Error processing file: {e}")
        return ""

@app.route('/api/export-paper', methods=['POST'])
def export_paper():
    """Export generated questions as a formatted exam paper"""
    try:
        data = request.get_json()
        
        if not data or 'questions' not in data:
            return jsonify({'error': 'No questions provided'}), 400
        
        # Generate formatted paper
        paper_content = question_generator.format_exam_paper(data['questions'])
        
        # Save to temporary file
        temp_file_path = 'static/temp_exam_paper.txt'
        with open(temp_file_path, 'w', encoding='utf-8') as f:
            f.write(paper_content)
        
        return send_file(
            temp_file_path,
            as_attachment=True,
            download_name='exam_paper.txt',
            mimetype='text/plain'
        )
        
    except Exception as e:
        logger.error(f"Error in export_paper: {str(e)}")
        return jsonify({'error': f'Failed to export paper: {str(e)}'}), 500

@app.route('/api/topics', methods=['GET'])
def get_topics():
    """Get available topics for topic-based quiz generation"""
    try:
        topics = topic_service.get_available_topics()
        return jsonify({
            'status': 'success',
            'topics': topics
        })
    except Exception as e:
        logger.error(f"Error getting topics: {str(e)}")
        return jsonify({'error': f'Failed to get topics: {str(e)}'}), 500

@app.route('/api/topics/<topic_id>', methods=['GET'])
def get_topic_details(topic_id):
    """Get detailed information about a specific topic"""
    try:
        topic_data = topic_service.get_topic_content(topic_id)
        
        if 'error' in topic_data:
            return jsonify({'error': topic_data['error']}), 404
        
        return jsonify({
            'status': 'success',
            'topic': topic_data
        })
    except Exception as e:
        logger.error(f"Error getting topic details: {str(e)}")
        return jsonify({'error': f'Failed to get topic details: {str(e)}'}), 500

@app.route('/api/topics/search', methods=['POST'])
def search_topics():
    """Search topics based on query"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({'error': 'Search query is required'}), 400
        
        query = data['query']
        results = topic_service.search_topics(query)
        
        return jsonify({
            'status': 'success',
            'query': query,
            'results': results
        })
    except Exception as e:
        logger.error(f"Error searching topics: {str(e)}")
        return jsonify({'error': f'Failed to search topics: {str(e)}'}), 500

@app.route('/api/generate-topic-questions', methods=['POST'])
def generate_topic_questions():
    """Generate questions based on selected topic and subtopics"""
    try:
        data = request.get_json()
        
        if not data or 'topic_id' not in data:
            return jsonify({'error': 'Topic ID is required'}), 400
        
        topic_id = data['topic_id']
        subtopics = data.get('subtopics', [])
        
        logger.info(f"Generating questions for topic: {topic_id}")
        if subtopics:
            logger.info(f"Selected subtopics: {subtopics}")
        
        # Generate topic-based questions
        result = topic_service.generate_topic_based_questions(topic_id, subtopics)
        
        if result['status'] == 'error':
            return jsonify({'error': result['error']}), 500
        
        # Calculate marks distribution
        questions = result['questions']
        total_marks = (
            len(questions['mcq']) * Config.MCQ_MARKS +
            len(questions['short']) * Config.SHORT_MARKS +
            len(questions['long']) * Config.LONG_MARKS
        )
        
        response_data = {
            'status': 'success',
            'topic': result['topic'],
            'selected_subtopics': result['selected_subtopics'],
            'questions': questions,
            'marks_distribution': {
                'mcq': len(questions['mcq']) * Config.MCQ_MARKS,
                'short': len(questions['short']) * Config.SHORT_MARKS,
                'long': len(questions['long']) * Config.LONG_MARKS,
                'total': total_marks
            },
            'content_source': result['content_source']
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error generating topic-based questions: {str(e)}")
        return jsonify({'error': f'Failed to generate topic-based questions: {str(e)}'}), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

# ==================== TEST FEATURE ENDPOINTS ====================

@app.route('/api/tests', methods=['GET'])
def get_all_tests():
    """Get all available tests"""
    try:
        result = test_service.get_all_tests()
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting tests: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tests/<test_id>', methods=['GET'])
def get_test(test_id):
    """Get a specific test by ID (with correct answers)"""
    try:
        result = test_service.get_test(test_id)
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 404
    except Exception as e:
        logger.error(f"Error getting test: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tests/<test_id>/student', methods=['GET'])
def get_test_for_student(test_id):
    """Get a test for student (without correct answers)"""
    try:
        logger.info(f"Getting test for student with ID: {test_id}")
        logger.info(f"Test ID type: {type(test_id)}")
        
        result = test_service.get_test_for_student(test_id)
        logger.info(f"Test service result: {result}")
        
        if result['success']:
            logger.info(f"Test found successfully for student")
            return jsonify(result)
        else:
            logger.warning(f"Test not found for student: {result.get('message', 'Unknown error')}")
            return jsonify(result), 404
    except Exception as e:
        logger.error(f"Error getting test for student: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tests', methods=['POST'])
def create_test():
    """Create a new test (Admin only)"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['title', 'questions']
        for field in required_fields:
            if field not in data:
                return jsonify({'success': False, 'error': f'Missing required field: {field}'}), 400
        
        # Validate questions
        questions = data.get('questions', [])
        if not questions:
            return jsonify({'success': False, 'error': 'At least one question is required'}), 400
        
        # Add unique IDs to questions
        for i, question in enumerate(questions):
            if 'id' not in question:
                question['id'] = f"q_{i+1}"
        
        # Get user ID from headers (implement proper JWT verification later)
        user_id = request.headers.get('X-User-ID', 'admin')
        data['created_by'] = user_id
        
        result = test_service.create_test(data)
        if result['success']:
            return jsonify(result), 201
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Error creating test: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tests/<test_id>/submit', methods=['POST'])
def submit_test(test_id):
    """Submit test answers for evaluation"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if 'answers' not in data:
            return jsonify({'success': False, 'error': 'Answers are required'}), 400
        
        # Add test_id to the data
        data['test_id'] = test_id
        
        result = test_service.submit_test_answers(test_id, data)
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Error submitting test: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tests/<test_id>/results', methods=['GET'])
def get_test_results(test_id):
    """Get results for a specific test"""
    try:
        result = test_service.get_test_results(test_id)
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting test results: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/results', methods=['GET'])
def get_all_results():
    """Get all test results"""
    try:
        result = test_service.get_all_results()
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting all results: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# Authentication Routes
@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['username', 'email', 'password', 'role']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'message': f'{field} is required'
                }), 400
        
        result = auth_service.register_user(data)
        
        if result['success']:
            return jsonify(result), 201
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Error in register: {e}")
        return jsonify({
            'success': False,
            'message': f'Registration failed: {str(e)}'
        }), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({
                'success': False,
                'message': 'Email and password are required'
            }), 400
        
        result = auth_service.login_user(data['email'], data['password'])
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 401
            
    except Exception as e:
        logger.error(f"Error in login: {e}")
        return jsonify({
            'success': False,
            'message': f'Login failed: {str(e)}'
        }), 500

@app.route('/api/auth/profile', methods=['GET'])
def get_profile():
    """Get user profile"""
    try:
        # Get user ID from JWT token (implement JWT verification)
        user_id = request.headers.get('X-User-ID')
        if not user_id:
            return jsonify({
                'success': False,
                'message': 'User ID required'
            }), 401
        
        result = auth_service.get_user_profile(user_id)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 404
            
    except Exception as e:
        logger.error(f"Error getting profile: {e}")
        return jsonify({
            'success': False,
            'message': f'Error getting profile: {str(e)}'
        }), 500

@app.route('/api/auth/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user profile"""
    try:
        # Get user ID from JWT token
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify({
                'success': False,
                'message': 'User ID required'
            }), 401
        
        data = request.get_json()
        result = auth_service.update_user_profile(user_id, data)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Error updating profile: {e}")
        return jsonify({
            'success': False,
            'message': f'Error updating profile: {str(e)}'
        }), 500

@app.route('/api/auth/teachers', methods=['GET'])
def get_teachers():
    """Get all teachers"""
    try:
        result = auth_service.get_all_teachers()
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error getting teachers: {e}")
        return jsonify({
            'success': False,
            'message': f'Error getting teachers: {str(e)}'
        }), 500

@app.route('/api/auth/students', methods=['GET'])
def get_students():
    """Get all students"""
    try:
        result = auth_service.get_all_students()
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error getting students: {e}")
        return jsonify({
            'success': False,
            'message': f'Error getting students: {str(e)}'
        }), 500

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('static/uploads', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    # Run the application
    app.run(
        host=os.environ.get('FLASK_HOST', '127.0.0.1'),
        port=int(os.environ.get('FLASK_PORT', 5000)),
        debug=app.config['DEBUG']
    )
