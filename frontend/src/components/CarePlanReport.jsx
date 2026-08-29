import React from 'react';

const CarePlanReport = ({ carePlan }) => {
  if (!carePlan) return null;
  const isEmergency = carePlan.is_emergency || carePlan.emergency_alert_triggered;
  const severityScore = carePlan.severity_score || 0;
  
  // Color gradient for severity
  const getSeverityColor = (score) => {
    if (score >= 8) return 'var(--accent-red)';
    if (score >= 5) return 'var(--accent-amber)';
    return 'var(--accent-green)';
  };
  
  const severityColor = getSeverityColor(severityScore);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {isEmergency && (
        <div style={{
          padding: '1.5rem', background: 'rgba(255, 23, 68, 0.1)', border: '1px solid var(--accent-red)',
          borderRadius: 'var(--radius-md)', animation: 'pulseGlow 2s infinite', textAlign: 'center',
          color: 'var(--accent-red)', fontWeight: 'bold', fontSize: '1.25rem'
        }}>
          🚨 EMERGENCY ALERT - Immediate Medical Attention Required
        </div>
      )}
      
      <div className="glass-card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
          <h3 style={{ fontFamily: 'var(--font-heading)' }}>Severity Assessment</h3>
          <div style={{ fontSize: '1.25rem', fontWeight: 'bold', color: severityColor }}>
            {severityScore}/10
          </div>
        </div>
        <div style={{ background: 'var(--bg-secondary)', borderRadius: 'var(--radius-xl)', height: '12px', overflow: 'hidden' }}>
          <div style={{
            height: '100%', width: `${(severityScore / 10) * 100}%`,
            background: `linear-gradient(90deg, var(--accent-green), ${severityColor})`,
            transition: 'width 1s ease-out'
          }}></div>
        </div>
      </div>

      <div className="glass-card" style={{ borderLeft: `4px solid ${severityColor}` }}>
        <h3 style={{ fontFamily: 'var(--font-heading)', marginBottom: '0.75rem' }}>Triage Summary</h3>
        <p style={{ color: 'var(--text-secondary)' }}>{carePlan.triage_summary}</p>
      </div>

      <div style={{ display: 'flex', gap: '1.5rem', flexWrap: 'wrap' }}>
        <div className="glass-card" style={{ flex: 1, minWidth: '300px' }}>
          <h3 style={{ fontFamily: 'var(--font-heading)', marginBottom: '1rem' }}>Routing</h3>
          <div style={{
            display: 'inline-block', padding: '0.5rem 1rem', background: 'var(--bg-secondary)',
            border: '1px solid var(--accent-cyan)', borderRadius: 'var(--radius-xl)', color: 'var(--accent-cyan)'
          }}>
            👨‍⚕️ {carePlan.recommended_specialist}
          </div>
        </div>

        <div className="glass-card" style={{ flex: 1, minWidth: '300px' }}>
          <h3 style={{ fontFamily: 'var(--font-heading)', marginBottom: '1rem' }}>Diagnostic Tests</h3>
          <ul style={{ listStyle: 'none', color: 'var(--text-secondary)' }}>
            {(carePlan.diagnostic_tests || []).map((test, idx) => (
              <li key={idx} style={{ marginBottom: '0.5rem' }}>🧪 {test}</li>
            ))}
          </ul>
        </div>
      </div>

      <div className="glass-card">
        <h3 style={{ fontFamily: 'var(--font-heading)', marginBottom: '1rem' }}>Treatment Plan</h3>
        <ol style={{ paddingLeft: '1.5rem', color: 'var(--text-secondary)' }}>
          {(carePlan.treatment_plan || []).map((step, idx) => (
            <li key={idx} style={{ marginBottom: '0.5rem', paddingLeft: '0.5rem' }}>{step}</li>
          ))}
        </ol>
      </div>

      <div className="glass-card">
        <h3 style={{ fontFamily: 'var(--font-heading)', marginBottom: '1rem' }}>Follow-up Instructions</h3>
        <ul style={{ listStyle: 'none', color: 'var(--text-secondary)' }}>
          {(carePlan.follow_up_instructions || []).map((inst, idx) => (
            <li key={idx} style={{ marginBottom: '0.5rem' }}>✓ {inst}</li>
          ))}
        </ul>
      </div>
    </div>
  );
};

export default CarePlanReport;
