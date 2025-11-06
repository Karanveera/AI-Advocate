import React, { useState, useEffect, useRef } from 'react';

function CaseChatbot({ caseId, caseData }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [apiStatus, setApiStatus] = useState('checking'); // checking, working, fallback
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Load chat history and check API status
    loadChatHistory();
    checkApiStatus();
  }, [caseId]);

  const checkApiStatus = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/case/test-gemini');
      const data = await response.json();
      
      if (data.success) {
        setApiStatus('working');
      } else {
        setApiStatus('fallback');
      }
    } catch (error) {
      console.error('API status check failed:', error);
      setApiStatus('fallback');
    }
  };

  const loadChatHistory = async () => {
    try {
      const response = await fetch(`http://localhost:5000/api/case/chat/history/${caseId}`);
      const data = await response.json();
      
      if (data.success) {
        setMessages(data.messages);
      }
    } catch (error) {
      console.error('Error loading chat history:', error);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage = input.trim();
    setInput('');
    
    // Add user message to UI immediately
    const tempUserMsg = {
      role: 'user',
      message: userMessage,
      timestamp: new Date().toISOString()
    };
    setMessages(prev => [...prev, tempUserMsg]);
    setLoading(true);

    try {
      const response = await fetch(`http://localhost:5000/api/case/chat/${caseId}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message: userMessage }),
      });

      const data = await response.json();

      if (data.success) {
        const assistantMsg = {
          role: 'assistant',
          message: data.response,
          timestamp: data.timestamp,
          source: data.source
        };
        setMessages(prev => [...prev, assistantMsg]);
        
        // Update API status based on response source
        if (data.source === 'gemini') {
          setApiStatus('working');
        } else if (data.source === 'fallback') {
          setApiStatus('fallback');
        }
      } else {
        // Show error message from bot
        const errorMsg = {
          role: 'assistant',
          message: `⚠️ Error: ${data.error || 'Failed to get response'}`,
          timestamp: new Date().toISOString(),
          isError: true
        };
        setMessages(prev => [...prev, errorMsg]);
      }
    } catch (error) {
      console.error('Chat error:', error);
      const errorMsg = {
        role: 'assistant',
        message: `⚠️ Connection error: ${error.message}. Please check if the backend server is running.`,
        timestamp: new Date().toISOString(),
        isError: true
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleGetInsights = async () => {
    setLoading(true);

    // Add user request to chat
    const insightRequest = {
      role: 'user',
      message: '💡 Requesting AI insights...',
      timestamp: new Date().toISOString()
    };
    setMessages(prev => [...prev, insightRequest]);

    try {
      const response = await fetch(`http://localhost:5000/api/case/insights/${caseId}`);
      const data = await response.json();

      if (data.success) {
        const insightMsg = {
          role: 'assistant',
          message: data.insights.response,
          timestamp: new Date().toISOString(),
          source: data.insights.source
        };
        setMessages(prev => [...prev, insightMsg]);
      }
    } catch (error) {
      console.error('Insights error:', error);
      const errorMsg = {
        role: 'assistant',
        message: '⚠️ Failed to get insights. Please try again.',
        timestamp: new Date().toISOString(),
        isError: true
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const suggestedQuestions = [
    "What are the key strengths of this case?",
    "What are the potential weaknesses?",
    "What legal precedents are relevant?",
    "What should be the next steps?",
    "Summarize the main arguments"
  ];

  const handleSuggestedQuestion = (question) => {
    setInput(question);
  };

  return (
    <div className="chatbot-container">
      <div className="chatbot-header">
        <h3>💬 AI Case Assistant</h3>
        <div className="case-info-badge">
          <span className="case-name">{caseData?.case_file?.filename || 'Case File'}</span>
        </div>
        {apiStatus === 'fallback' && (
          <div className="api-status-warning">
            ⚠️ Running in fallback mode - Configure GEMINI_API_KEY for full AI features
          </div>
        )}
        {apiStatus === 'working' && (
          <div className="api-status-success">
            ✅ AI Assistant Ready
          </div>
        )}
      </div>

      <div className="chat-messages">
        {messages.length === 0 ? (
          <div className="chat-welcome">
            <div className="welcome-icon">🤖</div>
            <h4>Welcome to AI Case Assistant!</h4>
            <p>I've analyzed your case file. Ask me anything about it.</p>
            
            <div className="suggested-questions">
              <p className="suggested-label">Try asking:</p>
              {suggestedQuestions.map((q, idx) => (
                <button 
                  key={idx}
                  className="suggested-question"
                  onClick={() => handleSuggestedQuestion(q)}
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((msg, idx) => (
            <div key={idx} className={`chat-message ${msg.role} ${msg.isError ? 'error' : ''}`}>
              <div className="message-avatar">
                {msg.role === 'user' ? '👤' : msg.isError ? '⚠️' : '🤖'}
              </div>
              <div className="message-content">
                <div className="message-text">{msg.message}</div>
                <div className="message-time">
                  {new Date(msg.timestamp).toLocaleTimeString()}
                  {msg.source && <span className="message-source"> • {msg.source}</span>}
                </div>
              </div>
            </div>
          ))
        )}
        
        {loading && (
          <div className="chat-message assistant">
            <div className="message-avatar">🤖</div>
            <div className="message-content">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-actions">
        <button 
          className="insights-button"
          onClick={handleGetInsights}
          disabled={loading}
        >
          💡 Get AI Insights
        </button>
      </div>

      <form className="chat-input-area" onSubmit={handleSendMessage}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a question about the case..."
          disabled={loading}
        />
        <button type="submit" disabled={loading || !input.trim()}>
          {loading ? '⏳' : '📤'}
        </button>
      </form>
    </div>
  );
}

export default CaseChatbot;
