import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from services.nlp_service import NLPService


class TestNLPService(unittest.TestCase):
    """Test cases for NLP Service"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures"""
        cls.nlp_service = NLPService()
    
    def test_sentiment_analysis_positive(self):
        """Test positive sentiment detection"""
        text = "This is an excellent and wonderful solution to the problem."
        result = self.nlp_service.analyze_sentiment(text)
        
        self.assertEqual(result['overall_sentiment'], 'positive')
        self.assertGreater(result['vader_compound'], 0)
    
    def test_sentiment_analysis_negative(self):
        """Test negative sentiment detection"""
        text = "This is a terrible and horrible situation that must be avoided."
        result = self.nlp_service.analyze_sentiment(text)
        
        self.assertEqual(result['overall_sentiment'], 'negative')
        self.assertLess(result['vader_compound'], 0)
    
    def test_keyword_extraction(self):
        """Test keyword extraction"""
        text = "Legal contract agreements require careful review and analysis."
        keywords = self.nlp_service.extract_keywords(text, top_n=5)
        
        self.assertIsInstance(keywords, list)
        self.assertTrue(len(keywords) > 0)
        self.assertIn('contract', [k.lower() for k in keywords])
    
    def test_complexity_calculation(self):
        """Test text complexity scoring"""
        simple_text = "This is simple. Very easy."
        complex_text = "The multifaceted implications of contemporary jurisprudential interpretations necessitate comprehensive analytical frameworks."
        
        simple_score = self.nlp_service.calculate_complexity(simple_text)
        complex_score = self.nlp_service.calculate_complexity(complex_text)
        
        self.assertLess(simple_score, complex_score)
    
    def test_query_classification_legal(self):
        """Test legal query classification"""
        text = "What are the legal implications of breach of contract?"
        query_type = self.nlp_service.classify_query_type(text)
        
        self.assertEqual(query_type, 'legal')
    
    def test_query_classification_ethical(self):
        """Test ethical query classification"""
        text = "Is it ethical to disclose confidential information?"
        query_type = self.nlp_service.classify_query_type(text)
        
        self.assertEqual(query_type, 'ethical')
    
    def test_query_classification_social(self):
        """Test social query classification"""
        text = "How does this policy affect social equality in our community?"
        query_type = self.nlp_service.classify_query_type(text)
        
        self.assertEqual(query_type, 'social')
    
    def test_text_summarization(self):
        """Test text summarization"""
        long_text = """
        Contract law is a fundamental area of law that governs agreements between parties.
        A contract requires several essential elements to be legally binding.
        These include an offer, acceptance, consideration, and mutual intent to be bound.
        Without these elements, a contract may be deemed invalid or unenforceable.
        Courts will examine whether all requirements were met when disputes arise.
        """
        
        summary = self.nlp_service.summarize_text(long_text, num_sentences=2)
        
        self.assertIsInstance(summary, str)
        self.assertLess(len(summary), len(long_text))


class TestAdvocacyEngine(unittest.TestCase):
    """Test cases for Advocacy Engine"""
    
    def setUp(self):
        """Set up test environment"""
        # This would require database setup
        pass
    
    def test_placeholder(self):
        """Placeholder test"""
        self.assertTrue(True)


if __name__ == '__main__':
    unittest.main()
