import React, { useState } from 'react';

const testCases = [
  { label: '🫀 Chest Pain', data: { name: 'John D.', age: 55, symptomDescription: 'Chest pain and shortness of breath, with tightness radiating to left arm', medicalHistory: 'Hypertension, high cholesterol', currentMedications: '' } },
  { label: '🤒 Fever & Headache', data: { name: 'Sarah M.', age: 28, symptomDescription: 'Persistent fever of 101°F and severe headache for 3 days, with body aches', medicalHistory: '', currentMedications: '' } },
  { label: '💊 Drug Reaction', data: { name: 'Alex R.', age: 35, symptomDescription: 'Mild skin rash appeared after starting new medication, itchy red patches on arms', medicalHistory: '', currentMedications: 'Amoxicillin 500mg' } },
  { label: '🧠 Neurological', data: { name: 'Maria L.', age: 62, symptomDescription: 'Sudden onset dizziness and blurred vision, difficulty maintaining balance', medicalHistory: 'Diabetes Type 2, managed with Metformin', currentMedications: '' } }
];

const PatientIntakeForm = ({ onSubmit, isLoading }) => {
  const [formData, setFormData] = useState({ name: '', age: '', symptomDescription: '', medicalHistory: '', currentMedications: '' });

  const handleChange = (e) => setFormData({ ...formData, [e.target.name]: e.target.value });
  const loadTestCase = (data) => setFormData(data);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!formData.symptomDescription) return;
    onSubmit(formData);
  };

  return (
    <div className="glass-card">
      <h2 style={{ fontFamily: 'var(--font-heading)', marginBottom: '1.5rem' }}>Patient Intake</h2>
      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem', flexWrap: 'wrap' }}>
        {testCases.map((tc, idx) => (
          <button 
            key={idx} 
            type="button"
            onClick={() => loadTestCase(tc.data)}
            style={{
              background: 'var(--bg-secondary)', border: '1px solid var(--border-glass)',
              color: 'var(--text-primary)', padding: '0.5rem 1rem', borderRadius: 'var(--radius-xl)',
              cursor: 'pointer', transition: 'all 0.2s', fontSize: '0.875rem'
            }}
          >
            {tc.label}
          </button>
        ))}
      </div>
      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <div style={{ display: 'flex', gap: '1rem' }}>
          <div style={{ flex: 1 }}>
            <label style={{ display: 'block', fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '0.25rem' }}>Name</label>
            <input type="text" name="name" value={formData.name} onChange={handleChange}
              style={{ width: '100%', padding: '0.75rem', background: 'var(--bg-secondary)', border: '1px solid var(--border-glass)', borderRadius: 'var(--radius-sm)', color: '#fff' }} />
          </div>
          <div style={{ width: '100px' }}>
            <label style={{ display: 'block', fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '0.25rem' }}>Age</label>
            <input type="number" name="age" value={formData.age} onChange={handleChange}
              style={{ width: '100%', padding: '0.75rem', background: 'var(--bg-secondary)', border: '1px solid var(--border-glass)', borderRadius: 'var(--radius-sm)', color: '#fff' }} />
          </div>
        </div>
        <div>
          <label style={{ display: 'block', fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '0.25rem' }}>Symptoms (Required) *</label>
          <textarea name="symptomDescription" value={formData.symptomDescription} onChange={handleChange} required rows={4}
            style={{ width: '100%', padding: '0.75rem', background: 'var(--bg-secondary)', border: '1px solid var(--border-glass)', borderRadius: 'var(--radius-sm)', color: '#fff', resize: 'vertical' }} />
        </div>
        <div>
          <label style={{ display: 'block', fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '0.25rem' }}>Medical History</label>
          <textarea name="medicalHistory" value={formData.medicalHistory} onChange={handleChange} rows={2}
            style={{ width: '100%', padding: '0.75rem', background: 'var(--bg-secondary)', border: '1px solid var(--border-glass)', borderRadius: 'var(--radius-sm)', color: '#fff', resize: 'vertical' }} />
        </div>
        <div>
          <label style={{ display: 'block', fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '0.25rem' }}>Current Medications</label>
          <input type="text" name="currentMedications" value={formData.currentMedications} onChange={handleChange}
            style={{ width: '100%', padding: '0.75rem', background: 'var(--bg-secondary)', border: '1px solid var(--border-glass)', borderRadius: 'var(--radius-sm)', color: '#fff' }} />
        </div>
        <button type="submit" disabled={isLoading} style={{
          padding: '1rem', background: 'linear-gradient(90deg, var(--accent-cyan), var(--accent-purple))',
          color: '#fff', border: 'none', borderRadius: 'var(--radius-md)', fontWeight: '600',
          cursor: isLoading ? 'not-allowed' : 'pointer', opacity: isLoading ? 0.7 : 1, marginTop: '1rem'
        }}>
          {isLoading ? 'Processing...' : 'Run Triage Analysis'}
        </button>
      </form>
    </div>
  );
};

export default PatientIntakeForm;
