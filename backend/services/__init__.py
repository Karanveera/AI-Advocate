"""Services package for AI Advocate"""

from .nlp_service import NLPService
from .advocacy_engine import AdvocacyEngine
from .context_analyzer import ContextAnalyzer
from .recommendation_engine import RecommendationEngine
from .file_processor import FileProcessor
from .gemini_chatbot import GeminiChatbot

__all__ = [
    'NLPService',
    'AdvocacyEngine',
    'ContextAnalyzer',
    'RecommendationEngine',
    'FileProcessor',
    'GeminiChatbot'
]
