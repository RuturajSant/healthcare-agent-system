import React, { useState } from 'react';
import './App.css';
import HealthStatus from './components/HealthStatus';
import PatientIntakeForm from './components/PatientIntakeForm';
import AgentWorkflowVisualizer from './components/AgentWorkflowVisualizer';
import CarePlanReport from './components/CarePlanReport';

function App() {
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [animatingStages, setAnimatingStages] = useState(new Set());

  const handleSubmit = async (formData) => {
    setIsLoading(true);
    setResult(null);
    setError(null);
    setAnimatingStages(new Set());
    
    try {
      const response = await fetch('http://localhost:8000/api/triage/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          symptom_description: formData.symptomDescription,
          medical_history: formData.medicalHistory,
          current_medications: formData.currentMedications,
          age: parseInt(formData.age) || null,
          name: formData.name
        }),
      });

      if (!response.ok) {
        throw new Error('Analysis failed');
      }

      const data = await response.json();
      
      if (data.success && data.care_plan) {
        // Simulate pipeline progression
        let currentStage = 0;
        const maxStage = 4;
        
        const animateNextStage = () => {
          if (currentStage <= maxStage) {
            setAnimatingStages(prev => {
              const newSet = new Set(prev);
              if (currentStage > 0) newSet.add(currentStage);
              return newSet;
            });
            currentStage++;
            setTimeout(animateNextStage, 800);
          } else {
            setResult(data.care_plan);
            setIsLoading(false);
          }
        };
        
        animateNextStage();
      } else {
        throw new Error('Invalid response format');
      }
    } catch (err) {
      console.error(err);
      setError('An error occurred during clinical triage analysis.');
      setIsLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1 className="app-title">Nexus Care System</h1>
        <p className="app-subtitle">Multi-Agent Clinical Triage & Coordination</p>
        <div style={{ marginTop: '1rem' }}>
          <HealthStatus />
        </div>
      </header>
      
      <main className="main-content">
        <div className="form-section">
          <PatientIntakeForm onSubmit={handleSubmit} isLoading={isLoading} />
        </div>
        
        <div className="results-section" style={{ display: (isLoading || result) ? 'block' : 'none' }}>
          {(isLoading || result) && (
            <AgentWorkflowVisualizer 
              agentTrace={result?.agent_trace || []} 
              animatingStages={animatingStages} 
            />
          )}
          {result && !isLoading && (
            <CarePlanReport carePlan={result} />
          )}
          {error && (
            <div style={{ color: 'var(--accent-red)', padding: '1rem', background: 'rgba(255,23,68,0.1)', borderRadius: 'var(--radius-md)' }}>
              {error}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
