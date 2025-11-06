from flask import Blueprint, request, jsonify
from models.database import db, Query, Analysis, KnowledgeBase
from services.advocacy_engine import AdvocacyEngine
from services.context_analyzer import ContextAnalyzer
import json
from datetime import datetime
from services.gemini_chatbot import GeminiChatbot

api_bp = Blueprint('api', __name__, url_prefix='/api')

advocacy_engine = AdvocacyEngine()
context_analyzer = ContextAnalyzer()
gemini_chatbot = GeminiChatbot()


@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat()
    }), 200


@api_bp.route('/analyze', methods=['POST'])
def analyze_query():
    """
    Main endpoint for analyzing queries
    """
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({'error': 'Query text is required'}), 400
        
        query_text = data['query']
        user_id = data.get('user_id')
        
        # Get user context
        user_context = context_analyzer.get_user_context(user_id) if user_id else {}
        
        # Perform analysis
        analysis_result = advocacy_engine.analyze_query(query_text, user_context)
        
        # Enrich context
        enriched_context = context_analyzer.enrich_context(
            query_text, 
            user_context, 
            analysis_result
        )
        
        # Save query
        query = Query(
            user_id=user_id,
            query_text=query_text,
            query_type=analysis_result['query_type'],
            context=json.dumps(enriched_context)
        )
        db.session.add(query)
        db.session.flush()
        
        # Save analysis
        analysis_id = advocacy_engine.save_analysis(query.id, analysis_result)
        
        db.session.commit()
        
        # Get contextual hints
        hints = context_analyzer.get_context_based_hints(enriched_context)
        
        return jsonify({
            'success': True,
            'query_id': query.id,
            'analysis_id': analysis_id,
            'result': {
                'summary': analysis_result['summary'],
                'query_type': analysis_result['query_type'],
                'sentiment': analysis_result['sentiment']['overall_sentiment'],
                'complexity_score': analysis_result['complexity_score'],
                'confidence_score': analysis_result['confidence_score'],
                'keywords': analysis_result['keywords'],
                'entities': analysis_result['entities'],
                'arguments': analysis_result['arguments'],
                'relevant_knowledge': analysis_result['relevant_knowledge'],
                'recommendation': analysis_result['recommendation'],
                'contextual_hints': hints
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@api_bp.route('/history', methods=['GET'])
def get_query_history():
    """Get user's query history"""
    try:
        user_id = request.args.get('user_id', type=int)
        limit = request.args.get('limit', 10, type=int)
        
        if not user_id:
            return jsonify({'error': 'User ID is required'}), 400
        
        queries = Query.query.filter_by(user_id=user_id)\
            .order_by(Query.timestamp.desc())\
            .limit(limit)\
            .all()
        
        history = []
        for query in queries:
            query_dict = query.to_dict()
            if query.analysis:
                query_dict['analysis'] = query.analysis.to_dict()
            history.append(query_dict)
        
        return jsonify({
            'success': True,
            'history': history
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/knowledge', methods=['GET'])
def get_knowledge():
    """Get knowledge base entries"""
    try:
        category = request.args.get('category')
        search = request.args.get('search')
        
        query = KnowledgeBase.query
        
        if category:
            query = query.filter_by(category=category)
        
        if search:
            query = query.filter(
                db.or_(
                    KnowledgeBase.topic.contains(search),
                    KnowledgeBase.content.contains(search)
                )
            )
        
        knowledge = query.order_by(KnowledgeBase.relevance_score.desc()).all()
        
        return jsonify({
            'success': True,
            'knowledge': [kb.to_dict() for kb in knowledge]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/knowledge', methods=['POST'])
def add_knowledge():
    """Add new knowledge base entry"""
    try:
        data = request.get_json()
        
        required_fields = ['category', 'topic', 'content']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        knowledge = KnowledgeBase(
            category=data['category'],
            topic=data['topic'],
            content=data['content'],
            keywords=json.dumps(data.get('keywords', [])),
            source=data.get('source', '')
        )
        
        db.session.add(knowledge)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'knowledge': knowledge.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@api_bp.route('/analysis/<int:analysis_id>', methods=['GET'])
def get_analysis(analysis_id):
    """Get specific analysis by ID"""
    try:
        analysis = Analysis.query.get(analysis_id)
        
        if not analysis:
            return jsonify({'error': 'Analysis not found'}), 404
        
        return jsonify({
            'success': True,
            'analysis': analysis.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/chat', methods=['POST'])
def general_chat():
    """
    Chat endpoint for general queries (non-case file)
    """
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({'error': 'Message is required'}), 400
        
        user_message = data['message']
        query_id = data.get('query_id')
        
        # Get analysis context if query_id provided
        analysis_context = None
        if query_id:
            query = Query.query.get(query_id)
            if query and query.analysis:
                analysis_data = query.analysis.to_dict()
                analysis_context = {
                    'query_type': query.query_type,
                    'keywords': json.loads(query.context).get('keywords', []) if query.context else [],
                    'sentiment': 'neutral',  # You can enhance this
                    'complexity_score': analysis_data.get('complexity_score', 0)
                }
        
        # Get AI response
        response_data = gemini_chatbot.general_query_chat(user_message, analysis_context)
        
        return jsonify({
            'success': True,
            'response': response_data['response'],
            'source': response_data.get('source', 'gemini'),
            'timestamp': datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500