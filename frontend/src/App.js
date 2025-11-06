import React, { useState } from 'react';
import './styles/main.css';
import Chat from './components/Chat';
import FileUpload from './components/FileUpload';
import CaseAnalysisView from './components/CaseAnalysisView';
import CaseChatbot from './components/CaseChatbot';
import AnalysisPanel from './components/AnalysisPanel';
import ArgumentsList from './components/ArgumentsList';
import RecommendationCard from './components/RecommendationCard';
import { analyzeQuery } from './services/api';

function App() {
  const [loading, setLoading] = useState(false);
  const [analysis, setAnalysis] = useState(null);
  const [error, setError] = useState(null);
  const [queryHistory, setQueryHistory] = useState([]);
  const [mode, setMode] = useState('query'); // 'query' or 'case'
  const [caseData, setCaseData] = useState(null);

  const handleQuerySubmit = async (queryText) => {
    setLoading(true);
    setError(null);

    try {
      const result = await analyzeQuery(queryText);
      
      setAnalysis(result.result);
      setQueryHistory(prev => [...prev, {
        query: queryText,
        timestamp: new Date(),
        result: result.result
      }]);
      
    } catch (err) {
      setError(err.message || 'An error occurred during analysis');
      console.error('Analysis error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleFileUploadSuccess = (data) => {
    setCaseData(data);
    setMode('case');
    setError(null);
  };

  const switchMode = (newMode) => {
    setMode(newMode);
    if (newMode === 'query') {
      setCaseData(null);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>⚖️ Justice Mind</h1>
        <p>Data-Driven Legal, Ethical & Social Decision Support</p>
      </header>

      <div className="mode-switcher">
        <button 
          className={mode === 'query' ? 'active' : ''}
          onClick={() => switchMode('query')}
        >
          💬 Text Query
        </button>
        <button 
          className={mode === 'case' ? 'active' : ''}
          onClick={() => switchMode('case')}
        >
          📁 Case File Analysis
        </button>
      </div>

      {mode === 'query' ? (
        <div className="app-container">
          <div className="left-panel">
            <Chat 
              onSubmit={handleQuerySubmit} 
              loading={loading}
              history={queryHistory}
            />
          </div>

          <div className="right-panel">
            {error && (
              <div className="error-banner">
                <strong>Error:</strong> {error}
              </div>
            )}

            {loading && (
              <div className="loading-container">
                <div className="spinner"></div>
                <p>Analyzing your query...</p>
              </div>
            )}

            {analysis && !loading && (
              <>
                <AnalysisPanel analysis={analysis} />
                
                {analysis.arguments && analysis.arguments.length > 0 && (
                  <ArgumentsList arguments={analysis.arguments} />
                )}
                
                {analysis.recommendation && (
                  <RecommendationCard recommendation={analysis.recommendation} />
                )}

                {analysis.relevant_knowledge && analysis.relevant_knowledge.length > 0 && (
                  <div className="knowledge-section">
                    <h3>📚 Relevant Knowledge</h3>
                    {analysis.relevant_knowledge.map((kb, idx) => (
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
              </>
            )}
          </div>
        </div>
      ) : (
        <div className="app-container case-mode">
          <div className="left-panel">
            {!caseData ? (
              <FileUpload onUploadSuccess={handleFileUploadSuccess} />
            ) : (
              <CaseChatbot 
                caseId={caseData.case_file.id}
                caseData={caseData}
              />
            )}
          </div>

          <div className="right-panel">
            {error && (
              <div className="error-banner">
                <strong>Error:</strong> {error}
              </div>
            )}

            {caseData && (
              <>
                <div className="case-file-info">
                  <h3>📄 {caseData.case_file.filename}</h3>
                  <div className="file-meta">
                    <span>📏 {caseData.case_file.file_size_mb} MB</span>
                    <span>📅 {new Date(caseData.case_file.uploaded_at).toLocaleString()}</span>
                  </div>
                </div>
                
                <CaseAnalysisView analysisData={caseData.analysis} />
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
