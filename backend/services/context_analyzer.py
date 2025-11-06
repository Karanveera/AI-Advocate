from typing import Dict, List
from datetime import datetime, timedelta
from models.database import db, Query, Analysis
import json


class ContextAnalyzer:
    """Analyzes conversation context for context-aware recommendations"""
    
    def __init__(self, window_size: int = 3):
        self.window_size = window_size
    
    def get_user_context(self, user_id: int = None) -> Dict:
        """
        Retrieve user's query history and build context
        """
        if not user_id:
            return {}
        
        # Get recent queries
        recent_queries = Query.query.filter_by(user_id=user_id)\
            .order_by(Query.timestamp.desc())\
            .limit(self.window_size)\
            .all()
        
        if not recent_queries:
            return {}
        
        # Extract patterns
        query_types = [q.query_type for q in recent_queries if q.query_type]
        topics = []
        
        for query in recent_queries:
            if query.analysis:
                # Extract keywords from previous analyses
                context_data = json.loads(query.context) if query.context else {}
                if 'keywords' in context_data:
                    topics.extend(context_data['keywords'])
        
        # Build context
        context = {
            'user_id': user_id,
            'recent_query_count': len(recent_queries),
            'dominant_query_type': max(set(query_types), key=query_types.count) if query_types else None,
            'recurring_topics': list(set(topics))[:5],
            'last_query_time': recent_queries[0].timestamp.isoformat() if recent_queries else None
        }
        
        return context
    
    def enrich_context(self, query_text: str, base_context: Dict, nlp_data: Dict) -> Dict:
        """
        Enrich context with current query analysis
        """
        enriched = base_context.copy()
        
        enriched.update({
            'current_query_type': nlp_data.get('query_type'),
            'keywords': nlp_data.get('keywords', []),
            'entities': nlp_data.get('entities', {}),
            'sentiment': nlp_data.get('sentiment', {}).get('overall_sentiment'),
            'complexity': nlp_data.get('complexity_score'),
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return enriched
    
    def detect_topic_shift(self, current_context: Dict, user_context: Dict) -> bool:
        """
        Detect if user has shifted to a new topic
        """
        if not user_context or not user_context.get('dominant_query_type'):
            return False
        
        current_type = current_context.get('current_query_type')
        previous_type = user_context.get('dominant_query_type')
        
        return current_type != previous_type
    
    def get_context_based_hints(self, context: Dict) -> List[str]:
        """
        Generate contextual hints based on user history
        """
        hints = []
        
        if context.get('dominant_query_type') == 'legal':
            hints.append("Consider consulting legal documentation or precedents")
        elif context.get('dominant_query_type') == 'ethical':
            hints.append("Review ethical guidelines and professional standards")
        elif context.get('dominant_query_type') == 'social':
            hints.append("Consider social impact and community perspectives")
        
        recurring_topics = context.get('recurring_topics', [])
        if recurring_topics:
            hints.append(f"Previous discussions involved: {', '.join(recurring_topics[:3])}")
        
        return hints
