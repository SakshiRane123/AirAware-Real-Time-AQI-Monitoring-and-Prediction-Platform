// src/components/HealthAdvice.jsx
import React from 'react';

const HealthAdvice = ({ data, aqi }) => {
  // Default data if none provided
  const advice = data || {
    general: 'Air quality information not available.',
    children: 'Take general precautions.',
    elderly: 'Take general precautions.',
    asthma_patients: 'Keep medications handy.',
    precautions: ['Stay informed about air quality'],
    mask_recommended: aqi > 100
  };

  const getAQICategory = (aqiValue) => {
    if (aqiValue <= 50) return 'Good';
    if (aqiValue <= 100) return 'Moderate';
    if (aqiValue <= 150) return 'Unhealthy for Sensitive Groups';
    if (aqiValue <= 200) return 'Unhealthy';
    if (aqiValue <= 300) return 'Very Unhealthy';
    return 'Hazardous';
  };

  const category = getAQICategory(aqi || 0);

  return (
    <div className="health-advice">
      <div style={{ 
        padding: '1rem', 
        backgroundColor: '#e8f5e9', 
        borderRadius: '8px',
        marginBottom: '1rem',
        borderLeft: '4px solid #4caf50'
      }}>
        <h4 style={{ marginBottom: '0.5rem', color: '#2e7d32' }}>
          Current AQI: {aqi || 'N/A'} ({category})
        </h4>
        <p style={{ fontWeight: '500' }}>{advice.general}</p>
      </div>

      <div style={{ marginBottom: '1.5rem' }}>
        <h4 style={{ 
          marginBottom: '1rem', 
          color: '#1976d2',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem'
        }}>
          <span>👨‍👩‍👧‍👦</span> Recommendations for Specific Groups
        </h4>
        
        <div style={{ 
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
          gap: '1rem'
        }}>
          <div style={{ 
            padding: '1rem',
            backgroundColor: '#fff3e0',
            borderRadius: '8px',
            border: '1px solid #ffe0b2'
          }}>
            <h5 style={{ 
              marginBottom: '0.5rem', 
              color: '#ef6c00',
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem'
            }}>
              <span>👶</span> Children
            </h5>
            <p>{advice.children}</p>
          </div>
          
          <div style={{ 
            padding: '1rem',
            backgroundColor: '#e3f2fd',
            borderRadius: '8px',
            border: '1px solid #bbdefb'
          }}>
            <h5 style={{ 
              marginBottom: '0.5rem', 
              color: '#1565c0',
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem'
            }}>
              <span>👴</span> Elderly
            </h5>
            <p>{advice.elderly}</p>
          </div>
          
          <div style={{ 
            padding: '1rem',
            backgroundColor: '#fce4ec',
            borderRadius: '8px',
            border: '1px solid #f8bbd9'
          }}>
            <h5 style={{ 
              marginBottom: '0.5rem', 
              color: '#c2185b',
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem'
            }}>
              <span>💊</span> Asthma Patients
            </h5>
            <p>{advice.asthma_patients}</p>
          </div>
        </div>
      </div>

      <div>
        <h4 style={{ 
          marginBottom: '1rem', 
          color: '#1976d2',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem'
        }}>
          <span>🛡️</span> Precautions
        </h4>
        
        <div style={{ 
          display: 'flex',
          flexWrap: 'wrap',
          gap: '0.5rem'
        }}>
          {advice.precautions && advice.precautions.map((precaution, index) => (
            <div 
              key={index}
              style={{
                padding: '0.5rem 1rem',
                backgroundColor: '#f5f5f5',
                borderRadius: '20px',
                fontSize: '0.875rem',
                border: '1px solid #e0e0e0'
              }}
            >
              {precaution}
            </div>
          ))}
        </div>
        
        {advice.mask_recommended && (
          <div style={{ 
            marginTop: '1rem',
            padding: '1rem',
            backgroundColor: '#fff3e0',
            borderRadius: '8px',
            border: '2px solid #ff9800',
            display: 'flex',
            alignItems: 'center',
            gap: '1rem'
          }}>
            <span style={{ fontSize: '1.5rem' }}>⚠️</span>
            <div>
              <strong>Mask Recommendation:</strong> It is recommended to wear an N95 mask when going outdoors.
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default HealthAdvice;