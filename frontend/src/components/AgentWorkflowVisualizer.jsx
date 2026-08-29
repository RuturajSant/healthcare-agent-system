import React, { useState } from 'react';

const stages = [
  { id: 1, name: 'Symptom Extraction', icon: '🔍', agents: ['SymptomExtraction'] },
  { id: 2, name: 'Knowledge Retrieval', icon: '📚', agents: ['KnowledgeRetrieval'] },
  { id: 3, name: 'Clinical Routing', icon: '🔀', agents: ['ClinicalRouter', 'SpecialistAnalysis'] },
  { id: 4, name: 'Care Coordination', icon: '📋', agents: ['CareCoordination'] },
];

const AgentWorkflowVisualizer = ({ agentTrace = [], animatingStages }) => {
  const [selectedStage, setSelectedStage] = useState(null);

  return (
    <div className="glass-card" style={{ marginBottom: '2rem' }}>
      <h3 style={{ fontFamily: 'var(--font-heading)', marginBottom: '1.5rem', textAlign: 'center' }}>AI Agent Pipeline</h3>
      <div className="workflow-pipeline" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', overflowX: 'auto', paddingBottom: '1rem' }}>
        {stages.map((stage, index) => {
          const isCompleted = animatingStages.has(stage.id);
          
          return (
            <React.Fragment key={stage.id}>
              <div 
                className={`workflow-node ${isCompleted ? 'completed' : 'pending'}`}
                onClick={() => isCompleted && setSelectedStage(selectedStage === stage.id ? null : stage.id)}
                style={{
                  minWidth: '140px', padding: '1rem', textAlign: 'center', cursor: isCompleted ? 'pointer' : 'default',
                  transition: 'all 0.4s', borderRadius: 'var(--radius-lg)', background: 'var(--bg-secondary)',
                  border: `1px solid ${isCompleted ? 'var(--accent-green)' : 'var(--border-glass)'}`,
                  boxShadow: isCompleted ? 'var(--shadow-glow-green)' : 'none',
                  opacity: isCompleted ? 1 : 0.4
                }}
              >
                <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>{stage.icon}</div>
                <div style={{ fontSize: '0.875rem', fontWeight: 600 }}>{stage.name}</div>
                {isCompleted && <div style={{ color: 'var(--accent-green)', fontSize: '0.75rem', marginTop: '0.25rem' }}>✓ Complete</div>}
              </div>
              {index < stages.length - 1 && (
                <div className={`workflow-connector ${animatingStages.has(stage.id) ? 'active' : ''}`} style={{
                  width: '60px', height: '3px', position: 'relative',
                  background: animatingStages.has(stage.id) ? 'linear-gradient(90deg, var(--accent-cyan), var(--accent-green))' : 'rgba(255,255,255,0.1)'
                }}></div>
              )}
            </React.Fragment>
          );
        })}
      </div>
      
      {selectedStage && (
        <div className="stage-details" style={{
          marginTop: '1.5rem', padding: '1.5rem', background: 'rgba(0,0,0,0.2)',
          borderRadius: 'var(--radius-md)', animation: 'fadeInUp 0.3s ease forwards'
        }}>
          <h4 style={{ color: 'var(--accent-cyan)', marginBottom: '1rem' }}>Stage Details</h4>
          {agentTrace.filter(t => t.stage === selectedStage).map((trace, i) => (
            <div key={i} style={{ marginBottom: '1rem' }}>
              <strong style={{ color: 'var(--text-primary)' }}>{trace.agent}</strong>
              <pre style={{
                background: 'var(--bg-primary)', padding: '1rem', borderRadius: 'var(--radius-sm)',
                overflowX: 'auto', fontSize: '0.875rem', color: 'var(--text-secondary)', marginTop: '0.5rem'
              }}>
                {JSON.stringify(trace.result, null, 2)}
              </pre>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default AgentWorkflowVisualizer;
