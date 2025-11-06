from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class User(db.Model):
    """User model for authentication"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    queries = db.relationship('Query', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }


class Query(db.Model):
    """Store user queries and context"""
    __tablename__ = 'queries'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    query_text = db.Column(db.Text, nullable=False)
    query_type = db.Column(db.String(50))  # legal, ethical, social
    context = db.Column(db.Text)  # JSON stored as text
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    analysis = db.relationship('Analysis', backref='query', uselist=False, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'query_text': self.query_text,
            'query_type': self.query_type,
            'context': json.loads(self.context) if self.context else {},
            'timestamp': self.timestamp.isoformat()
        }


class Analysis(db.Model):
    """Store AI analysis results"""
    __tablename__ = 'analyses'
    
    id = db.Column(db.Integer, primary_key=True)
    query_id = db.Column(db.Integer, db.ForeignKey('queries.id'), nullable=False)
    summary = db.Column(db.Text)
    sentiment_score = db.Column(db.Float)
    complexity_score = db.Column(db.Float)
    confidence_score = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    arguments = db.relationship('Argument', backref='analysis', lazy=True, cascade='all, delete-orphan')
    recommendation = db.relationship('Recommendation', backref='analysis', uselist=False, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'query_id': self.query_id,
            'summary': self.summary,
            'sentiment_score': self.sentiment_score,
            'complexity_score': self.complexity_score,
            'confidence_score': self.confidence_score,
            'created_at': self.created_at.isoformat(),
            'arguments': [arg.to_dict() for arg in self.arguments],
            'recommendation': self.recommendation.to_dict() if self.recommendation else None
        }


class Argument(db.Model):
    """Store identified arguments"""
    __tablename__ = 'arguments'
    
    id = db.Column(db.Integer, primary_key=True)
    analysis_id = db.Column(db.Integer, db.ForeignKey('analyses.id'), nullable=False)
    argument_type = db.Column(db.String(50))  # supporting, opposing, neutral
    content = db.Column(db.Text, nullable=False)
    strength_score = db.Column(db.Float)
    sources = db.Column(db.Text)  # JSON array of sources
    priority = db.Column(db.Integer, default=0)
    
    def to_dict(self):
        return {
            'id': self.id,
            'argument_type': self.argument_type,
            'content': self.content,
            'strength_score': self.strength_score,
            'sources': json.loads(self.sources) if self.sources else [],
            'priority': self.priority
        }


class Recommendation(db.Model):
    """Store AI recommendations"""
    __tablename__ = 'recommendations'
    
    id = db.Column(db.Integer, primary_key=True)
    analysis_id = db.Column(db.Integer, db.ForeignKey('analyses.id'), nullable=False)
    recommendation_text = db.Column(db.Text, nullable=False)
    reasoning = db.Column(db.Text)
    confidence = db.Column(db.Float)
    action_items = db.Column(db.Text)  # JSON array
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'recommendation_text': self.recommendation_text,
            'reasoning': self.reasoning,
            'confidence': self.confidence,
            'action_items': json.loads(self.action_items) if self.action_items else [],
            'created_at': self.created_at.isoformat()
        }


class KnowledgeBase(db.Model):
    """Store legal, ethical, and social knowledge"""
    __tablename__ = 'knowledge_base'
    
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False)  # legal, ethical, social
    topic = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    keywords = db.Column(db.Text)  # JSON array
    embedding = db.Column(db.Text)  # Stored as JSON array
    source = db.Column(db.String(500))
    relevance_score = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'category': self.category,
            'topic': self.topic,
            'content': self.content,
            'keywords': json.loads(self.keywords) if self.keywords else [],
            'source': self.source,
            'relevance_score': self.relevance_score
        }

class CaseFile(db.Model):
    """Store uploaded case files"""
    __tablename__ = 'case_files'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_type = db.Column(db.String(10), nullable=False)
    file_size = db.Column(db.Integer)
    extracted_text = db.Column(db.Text)
    summary = db.Column(db.Text)
    analysis_id = db.Column(db.Integer, db.ForeignKey('analyses.id'), nullable=True)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'file_type': self.file_type,
            'file_size': self.file_size,
            'file_size_mb': round(self.file_size / (1024 * 1024), 2) if self.file_size else 0,
            'uploaded_at': self.uploaded_at.isoformat(),
            'analysis_id': self.analysis_id
        }


class ChatMessage(db.Model):
    """Store chat messages"""
    __tablename__ = 'chat_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    case_file_id = db.Column(db.Integer, db.ForeignKey('case_files.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    role = db.Column(db.String(20), nullable=False)  # 'user' or 'assistant'
    message = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'role': self.role,
            'message': self.message,
            'timestamp': self.timestamp.isoformat()
        }


def init_db(app):
    """Initialize database with app context"""
    db.init_app(app)
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Seed initial knowledge base if empty
        if KnowledgeBase.query.count() == 0:
            seed_knowledge_base()


def seed_knowledge_base():
    """Seed initial knowledge base with sample data"""
    sample_knowledge = [
        {
            'category': 'legal',
            'topic': 'Contract Law Basics',
            'content': 'A contract requires offer, acceptance, consideration, and mutual intent to be bound. All parties must have legal capacity.',
            'keywords': json.dumps(['contract', 'offer', 'acceptance', 'consideration', 'legal capacity']),
            'source': 'Legal Fundamentals'
        },
        {
            'category': 'ethical',
            'topic': 'Professional Ethics',
            'content': 'Professional ethics require honesty, integrity, confidentiality, and avoiding conflicts of interest.',
            'keywords': json.dumps(['ethics', 'integrity', 'confidentiality', 'conflicts of interest']),
            'source': 'Ethics Guidelines'
        },
        {
            'category': 'social',
            'topic': 'Social Justice Principles',
            'content': 'Social justice emphasizes equality, human rights, fairness, and equitable distribution of resources.',
            'keywords': json.dumps(['justice', 'equality', 'human rights', 'fairness']),
            'source': 'Social Theory'
        }
    ]
    
    for knowledge in sample_knowledge:
        kb_entry = KnowledgeBase(**knowledge)
        db.session.add(kb_entry)
    
    db.session.commit()
