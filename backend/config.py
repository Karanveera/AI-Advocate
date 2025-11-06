import os
from datetime import timedelta

class Config:
    """Application configuration"""
    
    # Base directory
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Database
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(BASE_DIR, "data", "ai_advocate.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Security
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    
    # API Configuration
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
    
    # NLP Settings
    MAX_SEQUENCE_LENGTH = 512
    EMBEDDING_DIM = 768
    
    # Advocacy Engine Settings
    MIN_CONFIDENCE_THRESHOLD = 0.6
    MAX_ARGUMENTS_PER_QUERY = 5
    CONTEXT_WINDOW_SIZE = 3
    
    # Model paths
    MODELS_DIR = os.path.join(BASE_DIR, 'data', 'trained_models')
    
    # CORS
    CORS_ORIGINS = ['http://localhost:3000', 'http://127.0.0.1:3000']
