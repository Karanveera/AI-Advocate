from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from models.database import db, CaseFile, Query, ChatMessage
from services.file_processor import FileProcessor
from services.advocacy_engine import AdvocacyEngine
from services.gemini_chatbot import GeminiChatbot
import os
import json
from datetime import datetime

case_bp = Blueprint('case', __name__, url_prefix='/api/case')

# Configuration
UPLOAD_FOLDER = 'data/uploads'
ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Store active chatbot sessions (in production, use Redis or similar)
active_chats = {}

advocacy_engine = AdvocacyEngine()


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@case_bp.route('/upload', methods=['POST'])
def upload_case_file():
    """Upload and analyze case file"""
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        user_id = request.form.get('user_id', type=int)
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': f'File type not allowed. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'}), 400
        
        # Secure filename
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
        
        # Save file
        file.save(file_path)
        
        # Check file size
        file_size = os.path.getsize(file_path)
        if file_size > MAX_FILE_SIZE:
            os.remove(file_path)
            return jsonify({'error': 'File size exceeds 10MB limit'}), 400
        
        # Extract text from file
        file_extension = os.path.splitext(filename)[1]
        extracted_text = FileProcessor.process_file(file_path, file_extension)
        
        if not extracted_text or len(extracted_text) < 50:
            os.remove(file_path)
            return jsonify({'error': 'Could not extract meaningful text from file'}), 400
        
        # Analyze the case
        analysis_result = advocacy_engine.analyze_query(extracted_text, {})
        
        # Create query record
        query = Query(
            user_id=user_id,
            query_text=extracted_text[:1000],  # Store first 1000 chars
            query_type=analysis_result['query_type'],
            context=json.dumps({'file_upload': True, 'filename': filename})
        )
        db.session.add(query)
        db.session.flush()
        
        # Save analysis
        analysis_id = advocacy_engine.save_analysis(query.id, analysis_result)
        
        # Create case file record
        case_file = CaseFile(
            user_id=user_id,
            filename=filename,
            file_path=file_path,
            file_type=file_extension,
            file_size=file_size,
            extracted_text=extracted_text,
            summary=analysis_result['summary'],
            analysis_id=analysis_id
        )
        db.session.add(case_file)
        db.session.commit()
        
        # Initialize chatbot with case
        chatbot = GeminiChatbot()
        init_message = chatbot.initialize_chat_with_case(extracted_text, analysis_result)
        active_chats[case_file.id] = chatbot
        
        return jsonify({
            'success': True,
            'case_file': case_file.to_dict(),
            'analysis': {
                'summary': analysis_result['summary'],
                'query_type': analysis_result['query_type'],
                'sentiment': analysis_result['sentiment']['overall_sentiment'],
                'complexity_score': analysis_result['complexity_score'],
                'confidence_score': analysis_result['confidence_score'],
                'keywords': analysis_result['keywords'],
                'arguments': analysis_result['arguments'],
                'recommendation': analysis_result['recommendation'],
                'relevant_knowledge': analysis_result['relevant_knowledge']
            },
            'chat_initialized': True,
            'message': 'Case file uploaded and analyzed successfully. You can now chat about this case.'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        # Clean up file if it exists
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        return jsonify({'error': str(e)}), 500


@case_bp.route('/chat/<int:case_id>', methods=['POST'])
def chat_with_case(case_id):
    """Chat about a specific case"""
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({'error': 'Message is required'}), 400
        
        user_message = data['message']
        user_id = data.get('user_id')
        
        # Get case file
        case_file = CaseFile.query.get(case_id)
        if not case_file:
            return jsonify({'error': 'Case file not found'}), 404
        
        # Get or create chatbot session
        if case_id not in active_chats:
            # Reinitialize chat from database
            chatbot = GeminiChatbot()
            analysis_result = {
                'summary': case_file.summary,
                'query_type': 'legal',  # Default
                'keywords': []
            }
            chatbot.initialize_chat_with_case(case_file.extracted_text, analysis_result)
            active_chats[case_id] = chatbot
        
        chatbot = active_chats[case_id]
        
        # Get AI response
        response_data = chatbot.send_message(user_message)
        
        # Save chat messages
        user_msg = ChatMessage(
            case_file_id=case_id,
            user_id=user_id,
            role='user',
            message=user_message
        )
        db.session.add(user_msg)
        
        assistant_msg = ChatMessage(
            case_file_id=case_id,
            user_id=user_id,
            role='assistant',
            message=response_data['response']
        )
        db.session.add(assistant_msg)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'response': response_data['response'],
            'source': response_data.get('source', 'gemini'),
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@case_bp.route('/chat/history/<int:case_id>', methods=['GET'])
def get_chat_history(case_id):
    """Get chat history for a case"""
    try:
        messages = ChatMessage.query.filter_by(case_file_id=case_id)\
            .order_by(ChatMessage.timestamp.asc())\
            .all()
        
        return jsonify({
            'success': True,
            'messages': [msg.to_dict() for msg in messages]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@case_bp.route('/insights/<int:case_id>', methods=['GET'])
def get_case_insights(case_id):
    """Get AI-generated insights for a case"""
    try:
        if case_id not in active_chats:
            case_file = CaseFile.query.get(case_id)
            if not case_file:
                return jsonify({'error': 'Case file not found'}), 404
            
            chatbot = GeminiChatbot()
            analysis_result = {'summary': case_file.summary, 'query_type': 'legal', 'keywords': []}
            chatbot.initialize_chat_with_case(case_file.extracted_text, analysis_result)
            active_chats[case_id] = chatbot
        
        chatbot = active_chats[case_id]
        insights = chatbot.get_case_insights()
        
        return jsonify({
            'success': True,
            'insights': insights
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@case_bp.route('/list', methods=['GET'])
def list_case_files():
    """List all case files for a user"""
    try:
        user_id = request.args.get('user_id', type=int)
        
        query = CaseFile.query
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        cases = query.order_by(CaseFile.uploaded_at.desc()).all()
        
        return jsonify({
            'success': True,
            'cases': [case.to_dict() for case in cases]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@case_bp.route('/<int:case_id>', methods=['GET'])
def get_case_details(case_id):
    """Get detailed case information"""
    try:
        case_file = CaseFile.query.get(case_id)
        
        if not case_file:
            return jsonify({'error': 'Case file not found'}), 404
        
        case_dict = case_file.to_dict()
        case_dict['summary'] = case_file.summary
        case_dict['extracted_text_preview'] = case_file.extracted_text[:500] + '...' if len(case_file.extracted_text) > 500 else case_file.extracted_text
        
        return jsonify({
            'success': True,
            'case': case_dict
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@case_bp.route('/test-gemini', methods=['GET'])
def test_gemini():
    """Test Gemini API connection"""
    try:
        chatbot = GeminiChatbot()
        
        if not chatbot.model:
            return jsonify({
                'success': False,
                'error': 'Gemini API key not configured',
                'message': 'Please add GEMINI_API_KEY to your .env file'
            }), 400
        
        # Test simple message
        test_context = {
            'summary': 'Test case',
            'query_type': 'legal',
            'keywords': ['test']
        }
        
        chatbot.initialize_chat_with_case("This is a test case about contract law.", test_context)
        response = chatbot.send_message("Hello, can you help me?")
        
        return jsonify({
            'success': True,
            'test_response': response,
            'message': 'Gemini API is working!'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
