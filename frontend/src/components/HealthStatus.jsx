import React, { useState, useEffect } from 'react';

const HealthStatus = () => {
  const [connected, setConnected] = useState(false);
  const [providerInfo, setProviderInfo] = useState('Checking...');

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/health');
        if (response.ok) {
          setConnected(true);
          setProviderInfo('Connected to Care API');
        } else {
          setConnected(false);
          setProviderInfo('API Error');
        }
      } catch (error) {
        setConnected(false);
        setProviderInfo('Disconnected');
      }
    };
    
    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div style={{
      display: 'inline-flex',
      alignItems: 'center',
      gap: '8px',
      padding: '6px 12px',
      background: 'var(--bg-card)',
      border: '1px solid var(--border-glass)',
      borderRadius: 'var(--radius-xl)',
      fontSize: '0.875rem'
    }}>
      <div style={{
        width: '8px',
        height: '8px',
        borderRadius: '50%',
        background: connected ? 'var(--accent-green)' : 'var(--accent-red)',
        boxShadow: connected ? 'var(--shadow-glow-green)' : 'var(--shadow-glow-red)'
      }}></div>
      <span style={{ color: 'var(--text-secondary)' }}>{providerInfo}</span>
    </div>
  );
};

export default HealthStatus;
