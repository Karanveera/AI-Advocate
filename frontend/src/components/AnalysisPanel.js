import React from 'react';

function AnalysisPanel({ analysis }) {
  const getSentimentColor = (sentiment) => {
    switch(sentiment) {
      case 'positive': return '#4caf50';
      case 'negative': return '#f44336';
      default: return '#9e9e9e';
    }
  };

  const getConfidenceLevel = (score) => {
    if (score >= 0.7) return 'High';
    if (score >= 0.4) return 'Medium';
    return 'Low';
  };

  return (
    <div className="analysis-panel">
      <h2>Analysis Overview</h2>
      
      <div className="analysis-summary">
        <p>{analysis.summary}</p>
      </div>

      <div className="metrics-grid">
        <div className="metric-card">
          <label>Query Type</label>
          <div className="metric-value type-badge">
            {analysis.query_type}
          </div>
        </div>

        <div className="metric-card">
          <label>Sentiment</label>
          <div 
            className="metric-value"
            style={{ color: getSentimentColor(analysis.sentiment) }}
          >
            {analysis.sentiment}
          </div>
        </div>

        <div className="metric-card">
          <label>Complexity</label>
          <div className="metric-value">
            <div className="progress-bar">
              <div 
                className="progress-fill"
                style={{ width: `${analysis.complexity_score * 100}%` }}
              ></div>
            </div>
            <span>{(analysis.complexity_score * 100).toFixed(0)}%</span>
          </div>
        </div>

        <div className="metric-card">
          <label>Confidence</label>
          <div className="metric-value">
            {getConfidenceLevel(analysis.confidence_score)}
            <span className="score-detail">
              ({(analysis.confidence_score * 100).toFixed(0)}%)
            </span>
          </div>
        </div>
      </div>

      {analysis.keywords && analysis.keywords.length > 0 && (
        <div className="keywords-section">
          <label>Key Terms:</label>
          <div className="keywords-list">
            {analysis.keywords.map((keyword, idx) => (
              <span key={idx} className="keyword-tag">{keyword}</span>
            ))}
          </div>
        </div>
      )}

      {analysis.contextual_hints && analysis.contextual_hints.length > 0 && (
        <div className="hints-section">
          <label>💡 Contextual Hints:</label>
          <ul>
            {analysis.contextual_hints.map((hint, idx) => (
              <li key={idx}>{hint}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export default AnalysisPanel;
