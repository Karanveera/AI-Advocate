from typing import Dict, List, Tuple
import numpy as np
from models.database import db, Query, Analysis
from services.nlp_service import NLPService
import json


class RecommendationEngine:
    """Context-aware recommendation engine for personalized suggestions"""
    
    def __init__(self):
        self.nlp_service = NLPService()
    
    def generate_contextual_recommendation(
        self,
        current_query: str,
        user_history: List[Dict],
        analysis_result: Dict
    ) -> Dict:
        """
        Generate recommendations based on user context and history
        """
        # Analyze patterns in user history
        patterns = self._analyze_user_patterns(user_history)
        
        # Get domain-specific recommendations
        domain_recs = self._get_domain_recommendations(
            analysis_result['query_type'],
            analysis_result
        )
        
        # Personalize based on patterns
        personalized_recs = self._personalize_recommendations(
            domain_recs,
            patterns
        )
        
        return {
            'recommendations': personalized_recs,
            'user_patterns': patterns,
            'confidence': self._calculate_recommendation_confidence(patterns, domain_recs)
        }
    
    def _analyze_user_patterns(self, user_history: List[Dict]) -> Dict:
        """Analyze user query patterns"""
        if not user_history:
            return {}
        
        query_types = []
        topics = []
        sentiment_trends = []
        
        for item in user_history:
            if 'query_type' in item:
                query_types.append(item['query_type'])
            if 'keywords' in item:
                topics.extend(item['keywords'])
            if 'sentiment' in item:
                sentiment_trends.append(item['sentiment'])
        
        from collections import Counter
        
        return {
            'preferred_domains': Counter(query_types).most_common(3),
            'recurring_topics': Counter(topics).most_common(5),
            'sentiment_pattern': Counter(sentiment_trends).most_common(1)[0][0] if sentiment_trends else 'neutral',
            'query_frequency': len(user_history)
        }
    
    def _get_domain_recommendations(self, domain: str, analysis: Dict) -> List[Dict]:
        """Get domain-specific recommendations"""
        recommendations = []
        
        if domain == 'legal':
            recommendations = [
                {
                    'title': 'Consult Legal Expert',
                    'description': 'Seek professional legal advice for your specific situation',
                    'priority': 'high',
                    'category': 'professional_consultation'
                },
                {
                    'title': 'Review Relevant Case Law',
                    'description': 'Research similar legal precedents and court decisions',
                    'priority': 'medium',
                    'category': 'research'
                },
                {
                    'title': 'Document Everything',
                    'description': 'Keep detailed records of all relevant communications and documents',
                    'priority': 'high',
                    'category': 'documentation'
                }
            ]
        elif domain == 'ethical':
            recommendations = [
                {
                    'title': 'Review Ethics Guidelines',
                    'description': 'Consult relevant professional ethics codes and standards',
                    'priority': 'high',
                    'category': 'guidelines'
                },
                {
                    'title': 'Seek Peer Consultation',
                    'description': 'Discuss the ethical dilemma with trusted colleagues',
                    'priority': 'medium',
                    'category': 'consultation'
                },
                {
                    'title': 'Consider Stakeholder Impact',
                    'description': 'Analyze how your decision affects all involved parties',
                    'priority': 'high',
                    'category': 'analysis'
                }
            ]
        elif domain == 'social':
            recommendations = [
                {
                    'title': 'Community Engagement',
                    'description': 'Involve affected community members in the decision-making process',
                    'priority': 'high',
                    'category': 'engagement'
                },
                {
                    'title': 'Impact Assessment',
                    'description': 'Evaluate potential social and cultural impacts of your decision',
                    'priority': 'medium',
                    'category': 'assessment'
                },
                {
                    'title': 'Research Best Practices',
                    'description': 'Study successful approaches to similar social issues',
                    'priority': 'medium',
                    'category': 'research'
                }
            ]
        else:
            recommendations = [
                {
                    'title': 'Gather More Information',
                    'description': 'Collect additional data and perspectives on the issue',
                    'priority': 'high',
                    'category': 'research'
                },
                {
                    'title': 'Expert Consultation',
                    'description': 'Seek advice from relevant subject matter experts',
                    'priority': 'medium',
                    'category': 'consultation'
                }
            ]
        
        return recommendations
    
    def _personalize_recommendations(
        self,
        base_recommendations: List[Dict],
        patterns: Dict
    ) -> List[Dict]:
        """Personalize recommendations based on user patterns"""
        personalized = base_recommendations.copy()
        
        # Add pattern-based recommendations
        if patterns.get('query_frequency', 0) > 5:
            personalized.insert(0, {
                'title': 'Pattern Detected',
                'description': f"You frequently explore {patterns.get('sentiment_pattern', 'various')} topics. Consider developing a systematic approach.",
                'priority': 'medium',
                'category': 'insight'
            })
        
        # Sort by priority
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        personalized.sort(key=lambda x: priority_order.get(x['priority'], 3))
        
        return personalized
    
    def _calculate_recommendation_confidence(
        self,
        patterns: Dict,
        recommendations: List[Dict]
    ) -> float:
        """Calculate confidence in recommendations"""
        base_confidence = 0.5
        
        # Increase confidence with more user history
        history
