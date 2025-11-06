import React from 'react';
import AnalysisPanel from './AnalysisPanel';
import ArgumentsList from './ArgumentsList';
import RecommendationCard from './RecommendationCard';

function CaseAnalysisView({ analysisData }) {
  if (!analysisData) return null;

  return (
    <div className="case-analysis-view">
      <div className="case-header">
        <h2>📋 Case Analysis</h2>
      </div>

      <AnalysisPanel analysis={analysisData} />
      
      {analysisData.arguments && analysisData.arguments.length > 0 && (
        <ArgumentsList arguments={analysisData.arguments} />
      )}
      
      {analysisData.recommendation && (
        <RecommendationCard recommendation={analysisData.recommendation} />
      )}

      {analysisData.relevant_knowledge && analysisData.relevant_knowledge.length > 0 && (
        <div className="knowledge-section">
          <h3>📚 Relevant Legal Knowledge</h3>
          {analysisData.relevant_knowledge.map((kb, idx) => (
            <div key={idx} className="knowledge-card">
              <div className="knowledge-header">
                <span className="knowledge-category">{kb.category}</span>
                <span className="relevance-score">
                  {(kb.relevance_score * 100).toFixed(0)}% relevant
                </span>
              </div>
              <h4>{kb.topic}</h4>
              <p>{kb.content}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default CaseAnalysisView;
