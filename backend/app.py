from flask import Flask
from flask_cors import CORS
from config import Config
from models.database import db, init_db
from routes.api_routes import api_bp
from routes.auth_routes import auth_bp
from routes.case_routes import case_bp  # NEW
import os


def create_app(config_class=Config):
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Enable CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": app.config['CORS_ORIGINS']
        }
    })
    
    # Create necessary directories
    os.makedirs(os.path.join(app.config['BASE_DIR'], 'data'), exist_ok=True)
    os.makedirs(os.path.join(app.config['BASE_DIR'], 'data', 'uploads'), exist_ok=True)
    os.makedirs(app.config['MODELS_DIR'], exist_ok=True)
    
    # Initialize database
    init_db(app)
    
    # Register blueprints
    app.register_blueprint(api_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(case_bp)  # NEW
    
    @app.route('/')
    def index():
        return {
            'message': 'AI Advocate API',
            'version': '1.0.0',
            'status': 'running',
            'endpoints': {
                'analyze': '/api/analyze',
                'history': '/api/history',
                'knowledge': '/api/knowledge',
                'health': '/api/health',
                'register': '/api/auth/register',
                'login': '/api/auth/login',
                'profile': '/api/auth/profile',
                'upload_case': '/api/case/upload',  # NEW
                'chat': '/api/case/chat/<case_id>',  # NEW
                'case_list': '/api/case/list'  # NEW
            }
        }
    
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Endpoint not found'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return {'error': 'Internal server error'}, 500
    
    return app


if __name__ == '__main__':
    app = create_app()
    print("=" * 50)
    print("🚀 AI Advocate Server Starting...")
    print("=" * 50)
    print(f"📍 API available at: http://localhost:5000")
    print(f"📍 Frontend should run at: http://localhost:3000")
    print(f"📁 File uploads will be stored in: data/uploads/")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
