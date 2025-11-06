import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from nltk.sentiment import SentimentIntensityAnalyzer
from textblob import TextBlob
import spacy
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Dict, Tuple
import re

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')
    nltk.download('vader_lexicon')


class NLPService:
    """Natural Language Processing Service for text analysis"""
    
    def __init__(self):
        self.sia = SentimentIntensityAnalyzer()
        self.stop_words = set(stopwords.words('english'))
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Load spaCy model for NER and dependency parsing
        try:
            self.nlp = spacy.load('en_core_web_sm')
        except:
            print("Downloading spaCy model...")
            import subprocess
            subprocess.run(['python', '-m', 'spacy', 'download', 'en_core_web_sm'])
            self.nlp = spacy.load('en_core_web_sm')
    
    def analyze_sentiment(self, text: str) -> Dict[str, float]:
        """
        Analyze sentiment of text
        Returns: Dictionary with sentiment scores
        """
        # VADER sentiment
        vader_scores = self.sia.polarity_scores(text)
        
        # TextBlob sentiment
        blob = TextBlob(text)
        
        return {
            'vader_compound': vader_scores['compound'],
            'vader_positive': vader_scores['pos'],
            'vader_negative': vader_scores['neg'],
            'vader_neutral': vader_scores['neu'],
            'textblob_polarity': blob.sentiment.polarity,
            'textblob_subjectivity': blob.sentiment.subjectivity,
            'overall_sentiment': self._classify_sentiment(vader_scores['compound'])
        }
    
    def _classify_sentiment(self, compound_score: float) -> str:
        """Classify sentiment based on compound score"""
        if compound_score >= 0.05:
            return 'positive'
        elif compound_score <= -0.05:
            return 'negative'
        else:
            return 'neutral'
    
    def extract_keywords(self, text: str, top_n: int = 10) -> List[str]:
        """Extract important keywords from text"""
        doc = self.nlp(text)
        
        # Extract nouns, proper nouns, and adjectives
        keywords = []
        for token in doc:
            if (token.pos_ in ['NOUN', 'PROPN', 'ADJ'] and 
                not token.is_stop and 
                len(token.text) > 2):
                keywords.append(token.lemma_.lower())
        
        # Get frequency
        from collections import Counter
        keyword_freq = Counter(keywords)
        
        return [kw for kw, _ in keyword_freq.most_common(top_n)]
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract named entities from text"""
        doc = self.nlp(text)
        
        entities = {}
        for ent in doc.ents:
            if ent.label_ not in entities:
                entities[ent.label_] = []
            entities[ent.label_].append(ent.text)
        
        return entities
    
    def calculate_complexity(self, text: str) -> float:
        """
        Calculate text complexity score (0-1)
        Based on sentence length, vocabulary diversity, and readability
        """
        sentences = sent_tokenize(text)
        words = word_tokenize(text)
        
        if not sentences or not words:
            return 0.0
        
        # Average sentence length
        avg_sentence_length = len(words) / len(sentences)
        
        # Vocabulary diversity (unique words / total words)
        unique_words = set([w.lower() for w in words if w.isalpha()])
        vocab_diversity = len(unique_words) / len(words) if words else 0
        
        # Syllable complexity (simplified)
        avg_word_length = sum(len(w) for w in words if w.isalpha()) / len(words)
        
        # Normalize scores
        sentence_complexity = min(avg_sentence_length / 30, 1.0)  # 30 words = max
        word_complexity = min(avg_word_length / 10, 1.0)  # 10 chars = max
        
        # Weighted combination
        complexity = (sentence_complexity * 0.4 + 
                     word_complexity * 0.3 + 
                     vocab_diversity * 0.3)
        
        return round(complexity, 3)
    
    def get_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate sentence embeddings for semantic similarity"""
        embeddings = self.embedding_model.encode(texts)
        return embeddings
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts"""
        embeddings = self.get_embeddings([text1, text2])
        
        # Cosine similarity
        similarity = np.dot(embeddings[0], embeddings[1]) / (
            np.linalg.norm(embeddings[0]) * np.linalg.norm(embeddings[1])
        )
        
        return float(similarity)
    
    def extract_arguments(self, text: str) -> List[Dict[str, str]]:
        """
        Extract argument structures from text
        Identifies claim-evidence patterns
        """
        doc = self.nlp(text)
        sentences = list(doc.sents)
        
        arguments = []
        
        # Keywords indicating argumentative language
        claim_indicators = ['because', 'therefore', 'thus', 'since', 'consequently']
        evidence_indicators = ['according to', 'research shows', 'studies indicate', 
                              'evidence suggests', 'data shows']
        
        for sent in sentences:
            sent_text = sent.text.strip()
            sent_lower = sent_text.lower()
            
            arg_type = 'claim'
            
            # Check for evidence indicators
            if any(indicator in sent_lower for indicator in evidence_indicators):
                arg_type = 'evidence'
            # Check for claim indicators
            elif any(indicator in sent_lower for indicator in claim_indicators):
                arg_type = 'reasoning'
            
            if len(sent_text) > 20:  # Filter out very short sentences
                arguments.append({
                    'type': arg_type,
                    'content': sent_text
                })
        
        return arguments
    
    def classify_query_type(self, text: str) -> str:
        """
        Classify query into legal, ethical, or social category
        """
        text_lower = text.lower()
        
        legal_keywords = ['law', 'legal', 'contract', 'court', 'legislation', 
                         'regulation', 'rights', 'liability', 'statute', 'attorney']
        ethical_keywords = ['ethics', 'moral', 'ethical', 'integrity', 'right', 
                           'wrong', 'should', 'ought', 'duty', 'responsibility']
        social_keywords = ['social', 'society', 'community', 'culture', 'equality',
                          'justice', 'discrimination', 'public', 'welfare']
        
        legal_score = sum(1 for kw in legal_keywords if kw in text_lower)
        ethical_score = sum(1 for kw in ethical_keywords if kw in text_lower)
        social_score = sum(1 for kw in social_keywords if kw in text_lower)
        
        scores = {
            'legal': legal_score,
            'ethical': ethical_score,
            'social': social_score
        }
        
        # Return category with highest score, default to 'general'
        max_category = max(scores, key=scores.get)
        return max_category if scores[max_category] > 0 else 'general'
    
    def summarize_text(self, text: str, num_sentences: int = 3) -> str:
        """
        Generate extractive summary of text
        """
        sentences = sent_tokenize(text)
        
        if len(sentences) <= num_sentences:
            return text
        
        # Simple TF-IDF based summarization
        from sklearn.feature_extraction.text import TfidfVectorizer
        
        try:
            vectorizer = TfidfVectorizer(stop_words='english')
            tfidf_matrix = vectorizer.fit_transform(sentences)
            
            # Calculate sentence scores
            sentence_scores = tfidf_matrix.sum(axis=1).A1
            
            # Get top sentences
            top_indices = sentence_scores.argsort()[-num_sentences:][::-1]
            top_indices = sorted(top_indices)
            
            summary = ' '.join([sentences[i] for i in top_indices])
            return summary
        except:
            # Fallback: return first few sentences
            return ' '.join(sentences[:num_sentences])
