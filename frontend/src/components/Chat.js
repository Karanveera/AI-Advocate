import React, { useState } from 'react';

function Chat({ onSubmit, loading, history }) {
  const [input, setInput] = useState('');
  const [chatMode, setChatMode] = useState(false);
  const [chatMessages, setChatMessages] = useState([]);
  const [chatLoading, setChatLoading] = useState(false);
  const [currentQueryId, setCurrentQueryId] = useState(null);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim() && !loading) {
      onSubmit(input);
      setInput('');
    }
  };

  const handleAnalysisComplete = (queryId) => {
    setCurrentQueryId(queryId);
  };

  const handleChatMessage = async (message) => {
    if (!message.trim()) return;

    const userMsg = {
      role: 'user',
      message: message,
      timestamp: new Date().toISOString()
    };
    setChatMessages(prev => [...prev, userMsg]);
    setChatLoading(true);

    try {
      const response = await fetch('http://localhost:5000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          message: message,
          query_id: currentQueryId 
        }),
      });

      const data = await response.json();

      if (data.success) {
        const assistantMsg = {
          role: 'assistant',
          message: data.response,
          source: data.source,
          timestamp: data.timestamp
        };
        setChatMessages(prev => [...prev, assistantMsg]);
      } else {
        throw new Error(data.error || 'Failed to get response');
      }
    } catch (error) {
      console.error('Chat error:', error);
      const errorMsg = {
        role: 'assistant',
        message: `⚠️ Error: ${error.message}`,
        timestamp: new Date().toISOString(),
        isError: true
      };
      setChatMessages(prev => [...prev, errorMsg]);
    } finally {
      setChatLoading(false);
    }
  };

  const handleChatSubmit = (e) => {
    e.preventDefault();
    if (input.trim() && !chatLoading) {
      handleChatMessage(input);
      setInput('');
    }
  };

  return (
    <div className="chat-container">
      <div className="chat-mode-toggle">
        <button
          className={!chatMode ? 'active' : ''}
          onClick={() => setChatMode(false)}
        >
          📝 Analyze Query
        </button>
        <button
          className={chatMode ? 'active' : ''}
          onClick={() => setChatMode(true)}
        >
          💬 AI Chat
        </button>
      </div>

      {!chatMode ? (
        <>
          <div className="chat-history">
            <h3>Query History</h3>
            {history.length === 0 ? (
              <p className="empty-state">No queries yet. Start by asking a question!</p>
            ) : (
              history.slice().reverse().map((item, idx) => (
                <div key={idx} className="history-item">
                  <div className="history-query">{item.query}</div>
                  <div className="history-meta">
                    <span className="query-type">{item.result.query_type}</span>
                    <span className="timestamp">
                      {item.timestamp.toLocaleTimeString()}
                    </span>
                  </div>
                </div>
              ))
            )}
          </div>

          <form className="chat-input-form" onSubmit={handleSubmit}>
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Describe your legal, ethical, or social issue..."
              rows="4"
              disabled={loading}
            />
            <button type="submit" disabled={loading || !input.trim()}>
              {loading ? 'Analyzing...' : 'Analyze'}
            </button>
          </form>
        </>
      ) : (
        <>
          <div className="chat-messages-container">
            <h3>💬 AI Assistant</h3>
            <div className="chat-messages-list">
              {chatMessages.length === 0 ? (
                <div className="chat-empty">
                  <p>👋 Hi! I'm your AI assistant. Ask me anything about legal, ethical, or social issues.</p>
                  <div className="suggested-starters">
                    <button onClick={() => setInput("What are the penalties for fraud?")}>
                      What are the penalties for fraud?
                    </button>
                    <button onClick={() => setInput("Explain contract breach consequences")}>
                      Explain contract breach
                    </button>
                    <button onClick={() => setInput("What are my rights as a consumer?")}>
                      Consumer rights
                    </button>
                  </div>
                </div>
              ) : (
                chatMessages.map((msg, idx) => (
                  <div key={idx} className={`chat-bubble ${msg.role} ${msg.isError ? 'error' : ''}`}>
                    <div className="bubble-avatar">
                      {msg.role === 'user' ? '👤' : '🤖'}
                    </div>
                    <div className="bubble-content">
                      <div className="bubble-text">{msg.message}</div>
                      <div className="bubble-meta">
                        {new Date(msg.timestamp).toLocaleTimeString()}
                        {msg.source && <span> • {msg.source}</span>}
                      </div>
                    </div>
                  </div>
                ))
              )}
              {chatLoading && (
                <div className="chat-bubble assistant">
                  <div className="bubble-avatar">🤖</div>
                  <div className="bubble-content">
                    <div className="typing-indicator">
                      <span></span>
                      <span></span>
                      <span></span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>

          <form className="chat-input-form" onSubmit={handleChatSubmit}>
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask me anything..."
              disabled={chatLoading}
            />
            <button type="submit" disabled={chatLoading || !input.trim()}>
              {chatLoading ? '⏳' : '📤'}
            </button>
          </form>
        </>
      )}
    </div>
  );
}

export default Chat;
