from typing import Dict, List, Tuple
import json
from models.database import db, KnowledgeBase, Analysis, Argument, Recommendation
from services.nlp_service import NLPService
import numpy as np


class AdvocacyEngine:
    """Core engine for advocacy analysis and decision support"""
    
    def __init__(self):
        self.nlp_service = NLPService()
    
    def analyze_query(self, query_text: str, context: Dict = None) -> Dict:
        """
        Main analysis function that processes query and generates insights
        """
        # Extract basic NLP features
        sentiment = self.nlp_service.analyze_sentiment(query_text)
        complexity = self.nlp_service.calculate_complexity(query_text)
        keywords = self.nlp_service.extract_keywords(query_text)
        entities = self.nlp_service.extract_entities(query_text)
        query_type = self.nlp_service.classify_query_type(query_text)
        
        # Find relevant knowledge from knowledge base
        relevant_knowledge = self._find_relevant_knowledge(query_text, keywords, query_type)
        
        # Extract and analyze arguments
        extracted_args = self.nlp_service.extract_arguments(query_text)
        arguments = self._process_arguments(extracted_args, relevant_knowledge)
        
        # Generate recommendation
        recommendation = self._generate_recommendation(
            query_text, arguments, relevant_knowledge, context
        )
        
        # Calculate overall confidence
        confidence_score = self._calculate_confidence(
            sentiment, complexity, len(arguments), len(relevant_knowledge)
        )
        
        # Generate summary
        summary = self.nlp_service.summarize_text(query_text, num_sentences=2)
        
        return {
            'summary': summary,
            'sentiment': sentiment,
            'complexity_score': complexity,
            'confidence_score': confidence_score,
            'query_type': query_type,
            'keywords': keywords,
            'entities': entities,
            'arguments': arguments,
            'relevant_knowledge': relevant_knowledge,
            'recommendation': recommendation
        }
    
    def _find_relevant_knowledge(
        self, 
        query_text: str, 
        keywords: List[str],
        query_type: str,
        top_k: int = 5
    ) -> List[Dict]:
        """
        Find relevant knowledge from knowledge base using semantic search
        """
        # Get all knowledge entries of the same type
        if query_type in ['legal', 'ethical', 'social']:
            knowledge_entries = KnowledgeBase.query.filter_by(category=query_type).all()
        else:
            knowledge_entries = KnowledgeBase.query.all()
        
        if not knowledge_entries:
            return []
        
        # Calculate semantic similarity
        query_embedding = self.nlp_service.get_embeddings([query_text])[0]
        
        scored_knowledge = []
        for entry in knowledge_entries:
            content_embedding = self.nlp_service.get_embeddings([entry.content])[0]
            
            # Cosine similarity
            similarity = np.dot(query_embedding, content_embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(content_embedding)
            )
            
            # Keyword overlap bonus
            entry_keywords = json.loads(entry.keywords) if entry.keywords else []
            keyword_overlap = len(set(keywords) & set(entry_keywords)) / max(len(keywords), 1)
            
            # Combined score
            score = similarity * 0.7 + keyword_overlap * 0.3
            
            scored_knowledge.append({
                'entry': entry,
                'score': float(score)
            })
        
        # Sort by score and return top_k
        scored_knowledge.sort(key=lambda x: x['score'], reverse=True)
        
        return [
            {
                'id': item['entry'].id,
                'topic': item['entry'].topic,
                'content': item['entry'].content,
                'category': item['entry'].category,
                'relevance_score': round(item['score'], 3)
            }
            for item in scored_knowledge[:top_k] if item['score'] > 0.3
        ]
    
    def _process_arguments(
        self, 
        extracted_args: List[Dict],
        relevant_knowledge: List[Dict]
    ) -> List[Dict]:
        """
        Process and enhance extracted arguments with context
        """
        processed_arguments = []
        
        for arg in extracted_args:
            # Determine argument type (supporting, opposing, neutral)
            sentiment = self.nlp_service.analyze_sentiment(arg['content'])
            
            if sentiment['overall_sentiment'] == 'positive':
                arg_type = 'supporting'
            elif sentiment['overall_sentiment'] == 'negative':
                arg_type = 'opposing'
            else:
                arg_type = 'neutral'
            
            # Calculate strength based on sentiment intensity and length
            strength = abs(sentiment['vader_compound'])
            length_factor = min(len(arg['content'].split()) / 50, 1.0)
            strength_score = (strength * 0.7 + length_factor * 0.3)
            
            # Find related knowledge sources
            related_sources = []
            for knowledge in relevant_knowledge:
                similarity = self.nlp_service.calculate_similarity(
                    arg['content'], 
                    knowledge['content']
                )
                if similarity > 0.4:
                    related_sources.append({
                        'topic': knowledge['topic'],
                        'relevance': round(similarity, 3)
                    })
            
            processed_arguments.append({
                'argument_type': arg_type,
                'content': arg['content'],
                'strength_score': round(strength_score, 3),
                'sources': related_sources,
                'priority': len(related_sources)
            })
        
        # Sort by priority and strength
        processed_arguments.sort(
            key=lambda x: (x['priority'], x['strength_score']), 
            reverse=True
        )
        
        return processed_arguments[:5]  # Return top 5 arguments
    
    def _generate_recommendation(
        self,
        query_text: str,
        arguments: List[Dict],
        relevant_knowledge: List[Dict],
        context: Dict = None
    ) -> Dict:
        """
        Generate AI-driven recommendation based on analysis
        """
        # Analyze argument balance
        supporting_args = [a for a in arguments if a['argument_type'] == 'supporting']
        opposing_args = [a for a in arguments if a['argument_type'] == 'opposing']
        
        # Calculate recommendation direction
        support_strength = sum(a['strength_score'] for a in supporting_args)
        oppose_strength = sum(a['strength_score'] for a in opposing_args)
        
        # Generate recommendation text
        if support_strength > oppose_strength * 1.5:
            direction = "proceed with caution"
            reasoning = f"Analysis shows {len(supporting_args)} supporting arguments with strong evidence."
        elif oppose_strength > support_strength * 1.5:
            direction = "reconsider the approach"
            reasoning = f"Analysis reveals {len(opposing_args)} significant opposing factors."
        else:
            direction = "gather more information"
            reasoning = "Arguments are balanced; further investigation recommended."
        
        # Generate action items based on knowledge
        action_items = []
        for knowledge in relevant_knowledge[:3]:
            action_items.append(f"Review {knowledge['category']} considerations: {knowledge['topic']}")
        
        if not action_items:
            action_items = [
                "Consult with relevant experts",
                "Gather additional evidence",
                "Consider alternative perspectives"
            ]
        
        # Calculate confidence
        knowledge_confidence = min(len(relevant_knowledge) / 5, 1.0)
        argument_confidence = min(len(arguments) / 5, 1.0)
        confidence = (knowledge_confidence * 0.5 + argument_confidence * 0.5)
        
        recommendation_text = f"Based on the analysis, it is recommended to {direction}. {reasoning}"
        
        return {
            'recommendation_text': recommendation_text,
            'reasoning': reasoning,
            'confidence': round(confidence, 3),
            'action_items': action_items
        }
    
    def _calculate_confidence(
        self,
        sentiment: Dict,
        complexity: float,
        num_arguments: int,
        num_knowledge: int
    ) -> float:
        """
        Calculate overall confidence score for the analysis
        """
        # Sentiment clarity (less neutral = more confident)
        sentiment_clarity = 1 - sentiment['vader_neutral']
        
        # Complexity factor (moderate complexity is better)
        complexity_factor = 1 - abs(complexity - 0.5)
        
        # Data availability
        argument_factor = min(num_arguments / 5, 1.0)
        knowledge_factor = min(num_knowledge / 5, 1.0)
        
        # Weighted confidence
        confidence = (
            sentiment_clarity * 0.2 +
            complexity_factor * 0.2 +
            argument_factor * 0.3 +
            knowledge_factor * 0.3
        )
        
        return round(confidence, 3)
    
    def save_analysis(self, query_id: int, analysis_data: Dict) -> int:
        """
        Save analysis results to database
        """
        # Create analysis record
        analysis = Analysis(
            query_id=query_id,
            summary=analysis_data['summary'],
            sentiment_score=analysis_data['sentiment']['vader_compound'],
            complexity_score=analysis_data['complexity_score'],
            confidence_score=analysis_data['confidence_score']
        )
        db.session.add(analysis)
        db.session.flush()  # Get analysis ID
        
        # Save arguments
        for arg_data in analysis_data['arguments']:
            argument = Argument(
                analysis_id=analysis.id,
                argument_type=arg_data['argument_type'],
                content=arg_data['content'],
                strength_score=arg_data['strength_score'],
                sources=json.dumps(arg_data['sources']),
                priority=arg_data['priority']
            )
            db.session.add(argument)
        
        # Save recommendation
        rec_data = analysis_data['recommendation']
        recommendation = Recommendation(
            analysis_id=analysis.id,
            recommendation_text=rec_data['recommendation_text'],
            reasoning=rec_data['reasoning'],
            confidence=rec_data['confidence'],
            action_items=json.dumps(rec_data['action_items'])
        )
        db.session.add(recommendation)
        
        db.session.commit()
        
        return analysis.id
