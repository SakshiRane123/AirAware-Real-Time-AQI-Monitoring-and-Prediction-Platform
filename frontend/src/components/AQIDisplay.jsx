// src/components/AQIDisplay.jsx - FIXED VERSION
import React from 'react';
import { getAQIColor, getAQICategory } from '../services/api';

const AQIDisplay = ({ data }) => {
  // Safe data access with defaults
  const cityName = data?.city?.name || 'Unknown City';
  const cityState = data?.city?.state || '';
  const country = data?.city?.country || 'India';
  
  // Safely get coordinates
  const latitude = data?.city?.coordinates?.latitude;
  const longitude = data?.city?.coordinates?.longitude;
  const coordsText = latitude && longitude 
    ? `${parseFloat(latitude).toFixed(2)}°, ${parseFloat(longitude).toFixed(2)}°`
    : 'Coordinates not available';
  
  const aqi = data?.aqi || 0;
  const aqiColor = getAQIColor(aqi);
  const aqiCategory = getAQICategory(aqi);

  // Calculate AQI level (1-6)
  const getAQILevel = (aqiValue) => {
    if (aqiValue <= 50) return 1;
    if (aqiValue <= 100) return 2;
    if (aqiValue <= 150) return 3;
    if (aqiValue <= 200) return 4;
    if (aqiValue <= 300) return 5;
    return 6;
  };

  const aqiLevel = getAQILevel(aqi);

  // Safe weather data access
  const weather = data?.weather || {};
  const temperature = weather.temperature ? parseFloat(weather.temperature).toFixed(1) : 'N/A';
  const humidity = weather.humidity || 'N/A';
  const windSpeed = weather.wind_speed || 'N/A';
  const description = weather.description || 'N/A';

  // Safe pollutants data access
  const pollutantsData = data?.pollutants || {};
  
  // Pollutants to display
  const pollutants = [
    { key: 'pm25', label: 'PM2.5', unit: 'µg/m³', description: 'Fine particulate matter' },
    { key: 'pm10', label: 'PM10', unit: 'µg/m³', description: 'Coarse particulate matter' },
    { key: 'o3', label: 'Ozone', unit: 'µg/m³', description: 'Ground-level ozone' },
    { key: 'no2', label: 'NO₂', unit: 'µg/m³', description: 'Nitrogen dioxide' },
    { key: 'so2', label: 'SO₂', unit: 'µg/m³', description: 'Sulfur dioxide' },
    { key: 'co', label: 'CO', unit: 'µg/m³', description: 'Carbon monoxide' },
  ];

  // Format timestamp
  const timestamp = data?.timestamp ? new Date(data.timestamp).toLocaleString('en-IN', {
    timeZone: 'Asia/Kolkata',
    hour12: true,
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  }) : 'Not available';

  return (
    <div 
      className="aqi-display-card"
      style={{
        borderRadius: '12px',
        boxShadow: '0 8px 32px rgba(0, 0, 0, 0.1)',
        marginBottom: '2rem',
        borderLeft: `6px solid ${aqiColor}`,
        transition: 'transform 0.3s ease, box-shadow 0.3s ease',
        backgroundColor: 'white',
        overflow: 'hidden'
      }}
    >
      <div style={{ padding: '1.5rem' }}>
        {/* Header with City and AQI */}
        <div style={{ 
          display: 'flex', 
          justifyContent: 'space-between', 
          alignItems: 'flex-start', 
          marginBottom: '1.5rem',
          flexWrap: 'wrap',
          gap: '1rem'
        }}>
          <div>
            <h2 style={{ 
              fontSize: '1.75rem', 
              fontWeight: 'bold', 
              marginBottom: '0.5rem',
              color: '#333'
            }}>
              {cityName}
            </h2>
            <p style={{ color: '#666', marginBottom: '0.25rem' }}>
              {cityState ? `${cityState}, ${country}` : country}
            </p>
            <p style={{ color: '#888', fontSize: '0.875rem' }}>
              {coordsText}
            </p>
          </div>
          
          <div style={{ textAlign: 'center' }}>
            <div style={{ 
              fontSize: '3.5rem', 
              fontWeight: 'bold',
              color: aqiColor,
              lineHeight: 1,
              marginBottom: '0.5rem'
            }}>
              {aqi}
            </div>
            <div 
              style={{ 
                backgroundColor: aqiColor,
                color: 'white',
                fontWeight: 'bold',
                padding: '0.5rem 1rem',
                borderRadius: '20px',
                display: 'inline-block',
                fontSize: '0.9rem'
              }}
            >
              {aqiCategory}
            </div>
            <p style={{ 
              color: '#666', 
              fontSize: '0.75rem',
              marginTop: '0.25rem'
            }}>
              AQI Level {aqiLevel}/6
            </p>
          </div>
        </div>

        <hr style={{ 
          border: 'none',
          borderTop: '1px solid #e0e0e0',
          margin: '1.5rem 0'
        }} />

        {/* Weather Information */}
        <div style={{ marginBottom: '1.5rem' }}>
          <h3 style={{ 
            fontSize: '1.25rem',
            marginBottom: '1rem',
            color: '#1976d2',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <span>🌤️</span> Current Weather
          </h3>
          <div style={{ 
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
            gap: '1rem'
          }}>
            <div style={{ 
              display: 'flex', 
              alignItems: 'center', 
              gap: '0.75rem',
              padding: '0.75rem',
              backgroundColor: '#f8f9fa',
              borderRadius: '8px'
            }}>
              <span style={{ fontSize: '1.25rem' }}>🌡️</span>
              <div>
                <div style={{ fontWeight: '500' }}>Temperature</div>
                <div>{temperature}°C</div>
              </div>
            </div>
            
            <div style={{ 
              display: 'flex', 
              alignItems: 'center', 
              gap: '0.75rem',
              padding: '0.75rem',
              backgroundColor: '#f8f9fa',
              borderRadius: '8px'
            }}>
              <span style={{ fontSize: '1.25rem' }}>💧</span>
              <div>
                <div style={{ fontWeight: '500' }}>Humidity</div>
                <div>{humidity}%</div>
              </div>
            </div>
            
            <div style={{ 
              display: 'flex', 
              alignItems: 'center', 
              gap: '0.75rem',
              padding: '0.75rem',
              backgroundColor: '#f8f9fa',
              borderRadius: '8px'
            }}>
              <span style={{ fontSize: '1.25rem' }}>💨</span>
              <div>
                <div style={{ fontWeight: '500' }}>Wind Speed</div>
                <div>{windSpeed} m/s</div>
              </div>
            </div>
            
            <div style={{ 
              display: 'flex', 
              alignItems: 'center', 
              gap: '0.75rem',
              padding: '0.75rem',
              backgroundColor: '#f8f9fa',
              borderRadius: '8px'
            }}>
              <span style={{ fontSize: '1.25rem' }}>☁️</span>
              <div>
                <div style={{ fontWeight: '500' }}>Conditions</div>
                <div>{description}</div>
              </div>
            </div>
          </div>
        </div>

        <hr style={{ 
          border: 'none',
          borderTop: '1px solid #e0e0e0',
          margin: '1.5rem 0'
        }} />

        {/* Pollutant Levels */}
        <div>
          <h3 style={{ 
            fontSize: '1.25rem',
            marginBottom: '1rem',
            color: '#1976d2',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <span>📊</span> Pollutant Levels
          </h3>
          <div style={{ 
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fill, minmax(150px, 1fr))',
            gap: '1rem'
          }}>
            {pollutants.map(pollutant => {
              const value = pollutantsData[pollutant.key];
              const displayValue = value !== null && value !== undefined 
                ? parseFloat(value).toFixed(2) 
                : 'N/A';
              
              return (
                <div 
                  key={pollutant.key}
                  style={{ 
                    padding: '1rem', 
                    backgroundColor: '#f8f9fa', 
                    borderRadius: '8px',
                    textAlign: 'center',
                    border: '1px solid #e0e0e0',
                    transition: 'all 0.2s ease',
                    cursor: 'pointer'
                  }}
                  title={pollutant.description}
                  onMouseOver={(e) => {
                    e.currentTarget.style.backgroundColor = '#e9ecef';
                    e.currentTarget.style.transform = 'scale(1.02)';
                  }}
                  onMouseOut={(e) => {
                    e.currentTarget.style.backgroundColor = '#f8f9fa';
                    e.currentTarget.style.transform = 'scale(1)';
                  }}
                >
                  <div style={{ 
                    fontSize: '0.875rem', 
                    color: '#666',
                    marginBottom: '0.5rem'
                  }}>
                    {pollutant.label}
                  </div>
                  <div style={{ 
                    fontSize: '1.25rem', 
                    fontWeight: '500',
                    marginBottom: '0.25rem'
                  }}>
                    {displayValue}
                  </div>
                  <div style={{ 
                    fontSize: '0.75rem', 
                    color: '#888'
                  }}>
                    {pollutant.unit}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Timestamp */}
        <div style={{ 
          marginTop: '1.5rem', 
          paddingTop: '1rem', 
          borderTop: '1px dashed #ddd'
        }}>
          <p style={{ 
            color: '#666', 
            fontSize: '0.875rem'
          }}>
            Last updated: {timestamp}
          </p>
        </div>
      </div>
    </div>
  );
};

export default AQIDisplay;