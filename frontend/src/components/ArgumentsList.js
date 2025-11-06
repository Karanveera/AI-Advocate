import React from 'react';

function ArgumentsList({ arguments: args }) {
  const getArgumentIcon = (type) => {
    switch(type) {
      case 'supporting': return '✅';
      case 'opposing': return '❌';
      default: return '⚪';
    }
  };

  const getArgumentClass = (type) => {
    return `argument-card argument-${type}`;
  };

  return (
    <div className="arguments-section">
      <h3>🎯 Arguments Analysis</h3>
      
      <div className="arguments-list">
        {args.map((arg, idx) => (
          <div key={idx} className={getArgumentClass(arg.argument_type)}>
            <div className="argument-header">
              <span className="argument-icon">
                {getArgumentIcon(arg.argument_type)}
              </span>
              <span className="argument-type">
                {arg.argument_type.charAt(0).toUpperCase() + arg.argument_type.slice(1)}
              </span>
              <span className="argument-strength">
                Strength: {(arg.strength_score * 100).toFixed(0)}%
              </span>
            </div>
            
            <p className="argument-content">{arg.content}</p>
            
            {arg.sources && arg.sources.length > 0 && (
              <div className="argument-sources">
                <label>Related Sources:</label>
                <ul>
                  {arg.sources.map((source, sidx) => (
                    <li key={sidx}>
                      {source.topic} 
                      <span className="source-relevance">
                        ({(source.relevance * 100).toFixed(0)}%)
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default ArgumentsList;
