import React from 'react';

function RecommendationCard({ recommendation }) {
  return (
    <div className="recommendation-section">
      <h3>💼 AI Recommendation</h3>
      
      <div className="recommendation-card">
        <div className="recommendation-header">
          <span className="confidence-badge">
            Confidence: {(recommendation.confidence * 100).toFixed(0)}%
          </span>
        </div>
        
        <div className="recommendation-text">
          {recommendation.recommendation_text}
        </div>
        
        <div className="recommendation-reasoning">
          <label>Reasoning:</label>
          <p>{recommendation.reasoning}</p>
        </div>
        
        {recommendation.action_items && recommendation.action_items.length > 0 && (
          <div className="action-items">
            <label>📋 Suggested Actions:</label>
            <ol>
              {recommendation.action_items.map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ol>
          </div>
        )}
      </div>
    </div>
  );
}

export default RecommendationCard;
