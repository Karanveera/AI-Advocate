import google.generativeai as genai
from typing import List, Dict
import os
from config import Config


class GeminiChatbot:
    """AI Chatbot using Google Gemini API"""
    
    def __init__(self):
        # Configure Gemini API
        api_key = Config.GEMINI_API_KEY or os.getenv('GEMINI_API_KEY')
        self.model = None
        self.model_name = None
        
        if api_key and api_key.strip():
            try:
                genai.configure(api_key=api_key)
                
                # Try different model names in order of preference (using latest available models)
                model_options = [
                    'models/gemini-2.5-flash',          # Latest and fastest
                    'models/gemini-2.0-flash',          # Fast alternative
                    'models/gemini-flash-latest',       # Generic latest flash
                    'models/gemini-2.5-pro',            # More powerful
                    'models/gemini-pro-latest',         # Generic latest pro
                ]
                
                for model_name in model_options:
                    try:
                        print(f"🔄 Trying model: {model_name}")
                        self.model = genai.GenerativeModel(model_name)
                        # Test the model with a simple message
                        test_chat = self.model.start_chat(history=[])
                        test_response = test_chat.send_message("Hi")
                        
                        if test_response:
                            self.model_name = model_name
                            print(f"✅ Successfully connected to Gemini model: {model_name}")
                            self.chat = None
                            self.case_context = None
                            return
                    except Exception as model_error:
                        print(f"❌ Model {model_name} failed: {str(model_error)}")
                        continue
                
                # If all models failed
                print("⚠️ All Gemini models failed. Using fallback mode.")
                self.model = None
                
            except Exception as e:
                print(f"⚠️ Error configuring Gemini API: {e}")
                self.model = None
        else:
            print("⚠️ Warning: GEMINI_API_KEY not set. Chatbot will use fallback responses.")
            print("📝 Get your free API key from: https://aistudio.google.com/app/apikey")
    
    def initialize_chat_with_case(self, case_text: str, case_summary: Dict) -> str:
        """Initialize chat session with case context"""
        self.case_context = {
            'text': case_text,
            'summary': case_summary
        }
        
        # Create system prompt with case context
        system_prompt = f"""You are an expert legal AI assistant analyzing a case document.

CASE SUMMARY:
{case_summary.get('summary', 'N/A')}

CASE TYPE: {case_summary.get('query_type', 'N/A')}
KEY POINTS: {', '.join(case_summary.get('keywords', [])[:10])}

INSTRUCTIONS:
- Provide clear, concise legal analysis (keep responses under 200 words)
- Reference specific parts of the case when relevant
- Offer actionable insights and recommendations
- Keep responses focused and professional
- If asked about specific details, cite relevant sections
- Maintain objectivity and highlight both strengths and weaknesses
- Be conversational but expert

The user will ask questions about this case. Provide helpful, accurate responses."""
        
        if self.model:
            try:
                # Start new chat session with context
                self.chat = self.model.start_chat(history=[])
                
                # Send initial context (won't be visible to user)
                response = self.chat.send_message(system_prompt)
                
                return f"✅ Chat initialized with {self.model_name}. You can now ask questions about the case."
            except Exception as e:
                print(f"Error initializing chat: {e}")
                self.model = None  # Disable model on error
                return f"⚠️ Chat initialized in fallback mode due to error: {str(e)}"
        else:
            return "⚠️ Chat initialized in fallback mode - Configure GEMINI_API_KEY for AI features"
    
    def send_message(self, user_message: str) -> Dict:
        """Send message and get response"""
        if not self.case_context:
            return {
                'response': "Please upload a case file first to start the conversation.",
                'error': True
            }
        
        try:
            if self.model and self.chat:
                # Send message to Gemini
                response = self.chat.send_message(user_message)
                
                return {
                    'response': response.text,
                    'error': False,
                    'source': f'gemini-2.5'
                }
            else:
                # Fallback response without API
                return self._generate_fallback_response(user_message)
                
        except Exception as e:
            print(f"❌ Error in Gemini chat: {str(e)}")
            # Disable model and use fallback
            self.model = None
            return self._generate_fallback_response(user_message)
    
    def _generate_fallback_response(self, user_message: str) -> Dict:
        """Generate fallback response when API is not available"""
        message_lower = user_message.lower()
        
        # Simple keyword-based responses
        if any(word in message_lower for word in ['summary', 'summarize', 'overview', 'about']):
            response = f"**Case Summary:**\n\n{self.case_context['summary'].get('summary', 'No summary available')}"
        
        elif any(word in message_lower for word in ['argument', 'arguments', 'points']):
            args = self.case_context['summary'].get('arguments', [])
            if args:
                response = "**Key Arguments Found:**\n\n" + "\n".join([f"• {arg['content'][:150]}..." for arg in args[:3]])
            else:
                response = "No specific arguments identified in the analysis."
        
        elif any(word in message_lower for word in ['recommend', 'recommendation', 'suggest', 'advice', 'next']):
            rec = self.case_context['summary'].get('recommendation', {})
            response = f"**Recommendation:**\n\n{rec.get('recommendation_text', 'No specific recommendation available.')}"
            action_items = rec.get('action_items', [])
            if action_items:
                response += "\n\n**Suggested Actions:**\n" + "\n".join([f"{i+1}. {item}" for i, item in enumerate(action_items)])
        
        elif any(word in message_lower for word in ['strength', 'strong', 'positive']):
            response = "**Case Strengths:**\n\nFor detailed strength analysis, please configure the GEMINI_API_KEY.\n\n**To enable AI features:**\n1. Visit: https://aistudio.google.com/app/apikey\n2. Create a free API key\n3. Add to backend/.env: `GEMINI_API_KEY=your-key`\n4. Restart backend server"
        
        elif any(word in message_lower for word in ['weakness', 'weak', 'concern', 'problem']):
            response = "**Potential Concerns:**\n\nFor detailed weakness analysis, AI features need to be enabled.\n\n📝 Configure your Gemini API key for full analysis capabilities."
        
        elif any(word in message_lower for word in ['keyword', 'key', 'important', 'term']):
            keywords = self.case_context['summary'].get('keywords', [])
            response = f"**Key Terms Identified:** {', '.join(keywords[:10]) if keywords else 'None identified'}"
        
        elif any(word in message_lower for word in ['type', 'category', 'classification']):
            query_type = self.case_context['summary'].get('query_type', 'general')
            response = f"**Case Type:** {query_type.upper()}\n\nThis case has been classified as a {query_type} matter based on the content analysis."
        
        else:
            response = f"""I understand you're asking: "{user_message}"

**Fallback Mode Active** - Limited AI capabilities

**What I can tell you about this case:**
• Type: {self.case_context['summary'].get('query_type', 'N/A')}
• Key Terms: {', '.join(self.case_context['summary'].get('keywords', [])[:5])}

**Try asking:**
• "Summarize the case"
• "What are the arguments?"
• "What do you recommend?"
• "What are the key terms?"

**For Full AI Analysis:**
🔑 Get API key: https://aistudio.google.com/app/apikey
💾 Add to .env: `GEMINI_API_KEY=your-key`
🔄 Restart backend
"""
        
        return {
            'response': response,
            'error': False,
            'source': 'fallback'
        }
    
    def get_case_insights(self) -> Dict:
        """Get AI-generated insights about the case"""
        if not self.case_context:
            return {'error': 'No case loaded'}
        
        prompt = """Based on the case you're analyzing, provide a brief analysis with:

1. **Three Key Strengths** - What works in favor of this case
2. **Three Potential Concerns** - Areas that need attention
3. **Top 3 Next Steps** - Recommended actions

Keep it concise and actionable. Use bullet points."""
        
        return self.send_message(prompt)
    
    def general_query_chat(self, user_message: str, analysis_context: Dict = None) -> Dict:
        """
        Handle general queries without case file context
        """
        try:
            if self.model:
                # Create a temporary chat for this query
                temp_chat = self.model.start_chat(history=[])
                
                # Build context-aware prompt
                context_info = ""
                if analysis_context:
                    context_info = f"""
Previous Analysis Context:
- Query Type: {analysis_context.get('query_type', 'N/A')}
- Key Terms: {', '.join(analysis_context.get('keywords', [])[:5])}
- Sentiment: {analysis_context.get('sentiment', 'N/A')}
"""
                
                system_prompt = f"""You are an expert AI legal, ethical, and social advisor. 

{context_info}

User Question: {user_message}

Provide a clear, helpful response that:
- Directly answers the question
- Offers practical advice and insights
- Is concise (150-250 words)
- Uses bullet points when helpful
- Maintains a professional yet conversational tone

If it's a legal question, remind them to consult a licensed attorney for specific legal advice."""

                response = temp_chat.send_message(system_prompt)
                
                return {
                    'response': response.text,
                    'error': False,
                    'source': 'gemini-2.5'
                }
            else:
                return self._generate_general_fallback(user_message, analysis_context)
                
        except Exception as e:
            print(f"❌ Error in general chat: {str(e)}")
            return self._generate_general_fallback(user_message, analysis_context)

    def _generate_general_fallback(self, user_message: str, analysis_context: Dict = None) -> Dict:
        """Generate fallback response for general queries"""
        
        message_lower = user_message.lower()
        
        # Legal queries
        if any(word in message_lower for word in ['legal', 'law', 'section', 'ipc', 'court', 'judge']):
            response = f"""**Legal Inquiry Detected** ⚖️

Your question: "{user_message}"

**General Guidance:**
• For specific legal matters, consult a licensed attorney
• Legal answers depend on jurisdiction and specific circumstances
• Document all relevant information and communications
• Consider seeking legal aid if needed

**To get AI-powered legal analysis:**
🔑 Configure GEMINI_API_KEY for detailed responses
📝 Get free key: https://aistudio.google.com/app/apikey

**Immediate Resources:**
• Local legal aid services
• Bar association referral services
• Court self-help centers
"""
        
        # Ethical queries
        elif any(word in message_lower for word in ['ethical', 'ethics', 'moral', 'right', 'wrong']):
            response = f"""**Ethics Inquiry** 🤔

Your question: "{user_message}"

**Key Ethical Considerations:**
• Review relevant professional codes of conduct
• Consider impact on all stakeholders
• Seek guidance from ethics committees
• Document your decision-making process
• Consult with peers or mentors

**For AI-Powered Ethical Analysis:**
Enable Gemini API for comprehensive ethical framework analysis.
"""
        
        # Social queries
        elif any(word in message_lower for word in ['social', 'community', 'society', 'public']):
            response = f"""**Social Impact Question** 🌍

Your question: "{user_message}"

**Recommended Approach:**
• Engage with affected communities
• Research similar initiatives
• Consider diverse perspectives
• Evaluate long-term implications
• Seek input from stakeholders

**For Detailed AI Analysis:**
Configure Gemini API key for comprehensive social impact assessment.
"""
        
        else:
            response = f"""Thank you for your question: "{user_message}"

**Current Mode:** Basic Analysis (Fallback)

**For AI-Powered Intelligent Responses:**
1. 🔑 Get free Gemini API key: https://aistudio.google.com/app/apikey
2. 💾 Add to backend/.env: `GEMINI_API_KEY=your-key-here`
3. 🔄 Restart backend server: `python app.py`

**Alternative Options:**
• 📁 Upload a case file for document analysis
• 📝 Use the "Analyze Query" mode for structured analysis

**Your Query Analysis:**
"""
            
            if analysis_context:
                response += f"""
• Classification: {analysis_context.get('query_type', 'general').upper()}
• Sentiment: {analysis_context.get('sentiment', 'neutral')}
• Complexity: {int(analysis_context.get('complexity_score', 0) * 100)}%
• Key Terms: {', '.join(analysis_context.get('keywords', [])[:5])}
"""
        
        return {
            'response': response,
            'error': False,
            'source': 'fallback'
        }
    
    def reset_chat(self):
        """Reset chat session"""
        self.chat = None
        self.case_context = None
