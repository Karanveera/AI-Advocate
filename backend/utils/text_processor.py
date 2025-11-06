import re
from typing import List, Dict
import string


class TextProcessor:
    """Utility class for text processing operations"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)]', '', text)
        
        # Normalize quotes
        text = text.replace('"', '"').replace('"', '"')
        text = text.replace(''', "'").replace(''', "'")
        
        return text.strip()
    
    @staticmethod
    def truncate_text(text: str, max_length: int = 500, suffix: str = '...') -> str:
        """Truncate text to specified length"""
        if len(text) <= max_length:
            return text
        
        return text[:max_length - len(suffix)].rsplit(' ', 1)[0] + suffix
    
    @staticmethod
    def extract_sentences(text: str) -> List[str]:
        """Extract sentences from text"""
        # Simple sentence splitting
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    @staticmethod
    def remove_stopwords(words: List[str], custom_stopwords: List[str] = None) -> List[str]:
        """Remove common stopwords from word list"""
        from nltk.corpus import stopwords
        
        stop_words = set(stopwords.words('english'))
        
        if custom_stopwords:
            stop_words.update(custom_stopwords)
        
        return [word for word in words if word.lower() not in stop_words]
    
    @staticmethod
    def highlight_keywords(text: str, keywords: List[str]) -> str:
        """Highlight keywords in text (for display purposes)"""
        highlighted = text
        
        for keyword in keywords:
            pattern = re.compile(re.escape(keyword), re.IGNORECASE)
            highlighted = pattern.sub(f'**{keyword}**', highlighted)
        
        return highlighted
    
    @staticmethod
    def extract_quotes(text: str) -> List[str]:
        """Extract quoted text from document"""
        # Find text within quotes
        quotes = re.findall(r'"([^"]*)"', text)
        quotes.extend(re.findall(r"'([^']*)'", text))
        
        return [q.strip() for q in quotes if len(q.strip()) > 10]
    
    @staticmethod
    def normalize_whitespace(text: str) -> str:
        """Normalize all whitespace to single spaces"""
        return ' '.join(text.split())
    
    @staticmethod
    def count_words(text: str) -> int:
        """Count words in text"""
        return len(text.split())
    
    @staticmethod
    def get_reading_time(text: str, words_per_minute: int = 200) -> int:
        """Estimate reading time in minutes"""
        word_count = TextProcessor.count_words(text)
        return max(1, round(word_count / words_per_minute))
    
    @staticmethod
    def extract_numbers(text: str) -> List[float]:
        """Extract numerical values from text"""
        # Find integers and decimals
        numbers = re.findall(r'-?\d+\.?\d*', text)
        return [float(n) for n in numbers]
    
    @staticmethod
    def extract_dates(text: str) -> List[str]:
        """Extract potential date strings from text"""
        # Simple date pattern matching
        date_patterns = [
            r'\d{1,2}/\d{1,2}/\d{2,4}',  # MM/DD/YYYY
            r'\d{4}-\d{2}-\d{2}',         # YYYY-MM-DD
            r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}'  # DD Month YYYY
        ]
        
        dates = []
        for pattern in date_patterns:
            dates.extend(re.findall(pattern, text, re.IGNORECASE))
        
        return dates
    
    @staticmethod
    def calculate_text_similarity(text1: str, text2: str) -> float:
        """Calculate simple Jaccard similarity between two texts"""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
