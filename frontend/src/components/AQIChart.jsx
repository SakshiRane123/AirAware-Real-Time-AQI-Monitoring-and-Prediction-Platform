// src/components/AQIChart.jsx - FIXED VERSION
import React from 'react';

const AQIChart = ({ history, predictions, city }) => {
  console.log('📊 Chart data:', { history, predictions, city });
  
  // Transform history data for chart - make sure it's last 7 days
  const chartData = history && history.length > 0 
    ? history.slice(-7).reverse().map((item, index) => ({
        label: item.date ? new Date(item.date).toLocaleDateString('en-IN', { weekday: 'short' }) : `Day -${7 - index}`,
        aqi: item.aqi || item.avg_aqi || 0,
        date: item.date || `Past ${index + 1}`,
        type: 'history'
      }))
    : Array.from({ length: 7 }, (_, i) => ({
        label: `Day -${7 - i}`,
        aqi: Math.round(Math.random() * 100 + 150),
        date: `Past ${i + 1}`,
        type: 'mock'
      }));

  // Transform predictions data
  const predictionData = predictions && predictions.length > 0
    ? predictions.map((pred, index) => ({
        label: pred.date ? new Date(pred.date).toLocaleDateString('en-IN', { weekday: 'short' }) : `Day +${index + 1}`,
        aqi: pred.predicted_aqi || 150,
        confidence: pred.confidence || 0.7,
        category: pred.category || 'Moderate',
        date: pred.date || `Future ${index + 1}`,
        type: 'prediction'
      }))
    : Array.from({ length: 3 }, (_, i) => ({
        label: `Day +${i + 1}`,
        aqi: Math.round(Math.random() * 50 + 150),
        confidence: 0.8 - (i * 0.1),
        category: 'Moderate',
        date: `Future ${i + 1}`,
        type: 'mock'
      }));

  // Combine history and predictions for full chart
  const allData = [...chartData, ...predictionData];
  const maxAqi = Math.max(...allData.map(d => d.aqi), 200);

  return (
    <div className="aqi-chart" style={{ backgroundColor: 'white', padding: '1.5rem', borderRadius: '12px', boxShadow: '0 2px 10px rgba(0,0,0,0.05)' }}>
      <h4 style={{ marginBottom: '1.5rem', color: '#333', fontSize: '1.25rem' }}>
        📈 AQI Trends for {city}
      </h4>
      
      {/* Combined Chart Visualization */}
      <div style={{ marginBottom: '2rem' }}>
        <div style={{ 
          display: 'flex', 
          alignItems: 'flex-end', 
          height: '200px',
          gap: '0.5rem',
          padding: '1rem',
          backgroundColor: '#f8f9fa',
          borderRadius: '8px',
          border: '1px solid #e0e0e0',
          position: 'relative'
        }}>
          {/* History Section (Past 7 days) */}
          {chartData.map((item, index) => {
            const height = (item.aqi / maxAqi) * 150;
            const color = item.aqi <= 50 ? '#00E400' :
                         item.aqi <= 100 ? '#FFFF00' :
                         item.aqi <= 150 ? '#FF7E00' :
                         item.aqi <= 200 ? '#FF0000' :
                         item.aqi <= 300 ? '#99004C' : '#7E0023';
            
            return (
              <div key={`history-${index}`} style={{ 
                display: 'flex', 
                flexDirection: 'column', 
                alignItems: 'center',
                flex: 1
              }}>
                <div style={{ 
                  height: `${height}px`,
                  width: '20px',
                  backgroundColor: color,
                  borderRadius: '4px 4px 0 0',
                  marginBottom: '0.5rem',
                  opacity: 0.8
                }} />
                <div style={{ fontWeight: 'bold', fontSize: '0.8rem' }}>{item.aqi}</div>
                <div style={{ fontSize: '0.7rem', color: '#666', marginTop: '0.25rem' }}>{item.label}</div>
              </div>
            );
          })}
          
          {/* Divider between history and predictions */}
          <div style={{
            position: 'absolute',
            left: `${(chartData.length / allData.length) * 100}%`,
            top: '10%',
            bottom: '15%',
            width: '2px',
            backgroundColor: '#1976d2',
            borderLeft: '2px dashed #1976d2'
          }}>
            <div style={{
              position: 'absolute',
              top: '-25px',
              left: '-15px',
              backgroundColor: '#1976d2',
              color: 'white',
              padding: '2px 6px',
              borderRadius: '4px',
              fontSize: '0.7rem',
              whiteSpace: 'nowrap'
            }}>
              NOW
            </div>
          </div>
          
          {/* Predictions Section (Next 3 days) */}
          {predictionData.map((pred, index) => {
            const height = (pred.aqi / maxAqi) * 150;
            const color = pred.aqi <= 50 ? '#00E400' :
                         pred.aqi <= 100 ? '#FFFF00' :
                         pred.aqi <= 150 ? '#FF7E00' :
                         pred.aqi <= 200 ? '#FF0000' :
                         pred.aqi <= 300 ? '#99004C' : '#7E0023';
            
            return (
              <div key={`pred-${index}`} style={{ 
                display: 'flex', 
                flexDirection: 'column', 
                alignItems: 'center',
                flex: 1
              }}>
                <div style={{ 
                  height: `${height}px`,
                  width: '25px',
                  backgroundColor: color,
                  borderRadius: '4px 4px 0 0',
                  marginBottom: '0.5rem',
                  position: 'relative',
                  border: '2px solid white',
                  boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
                }}>
                  {/* Confidence indicator */}
                  {pred.confidence && (
                    <div style={{
                      position: 'absolute',
                      top: '-25px',
                      left: '50%',
                      transform: 'translateX(-50%)',
                      backgroundColor: '#4caf50',
                      color: 'white',
                      padding: '2px 6px',
                      borderRadius: '10px',
                      fontSize: '0.7rem',
                      whiteSpace: 'nowrap'
                    }}>
                      {(pred.confidence * 100).toFixed(0)}%
                    </div>
                  )}
                </div>
                <div style={{ fontWeight: 'bold', fontSize: '0.9rem' }}>{pred.aqi}</div>
                <div style={{ fontSize: '0.7rem', color: '#666', marginTop: '0.25rem' }}>{pred.label}</div>
              </div>
            );
          })}
        </div>
        
        {/* Legend */}
        <div style={{ 
          display: 'flex', 
          justifyContent: 'center', 
          gap: '2rem', 
          marginTop: '1rem',
          fontSize: '0.8rem',
          color: '#666'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <div style={{ width: '12px', height: '12px', backgroundColor: '#888', opacity: 0.7 }}></div>
            <span>Past 7 Days (History)</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <div style={{ width: '12px', height: '12px', backgroundColor: '#1976d2', border: '2px solid white', boxShadow: '0 1px 3px rgba(0,0,0,0.2)' }}></div>
            <span>Next 3 Days (ML Predictions)</span>
          </div>
        </div>
      </div>

      {/* Predictions Details */}
      <div style={{ 
        backgroundColor: '#f0f7ff', 
        padding: '1.5rem', 
        borderRadius: '8px',
        border: '1px solid #bbdefb'
      }}>
        <h4 style={{ 
          marginBottom: '1rem', 
          color: '#1976d2',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem'
        }}>
          <span>🔮</span> 3-Day ML Predictions
        </h4>
        
        <div style={{ 
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '1rem'
        }}>
          {predictionData.map((pred, index) => {
            const categoryColor = pred.aqi <= 50 ? '#00E400' :
                                pred.aqi <= 100 ? '#FFFF00' :
                                pred.aqi <= 150 ? '#FF7E00' :
                                pred.aqi <= 200 ? '#FF0000' :
                                pred.aqi <= 300 ? '#99004C' : '#7E0023';
            
            return (
              <div key={index} style={{
                padding: '1rem',
                backgroundColor: 'white',
                borderRadius: '8px',
                border: `2px solid ${categoryColor}`,
                boxShadow: '0 2px 8px rgba(0,0,0,0.05)'
              }}>
                <div style={{ 
                  display: 'flex', 
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  marginBottom: '0.5rem'
                }}>
                  <div style={{ fontWeight: 'bold', fontSize: '1.1rem' }}>
                    Day {index + 1}
                  </div>
                  <div style={{ 
                    backgroundColor: categoryColor,
                    color: 'white',
                    padding: '2px 8px',
                    borderRadius: '12px',
                    fontSize: '0.8rem',
                    fontWeight: 'bold'
                  }}>
                    {pred.category || 'Moderate'}
                  </div>
                </div>
                
                <div style={{ fontSize: '1.5rem', fontWeight: 'bold', marginBottom: '0.5rem' }}>
                  {pred.aqi.toFixed(1)} AQI
                </div>
                
                <div style={{ fontSize: '0.9rem', color: '#666', marginBottom: '0.5rem' }}>
                  <strong>Date:</strong> {pred.date}
                </div>
                
                <div style={{ 
                  display: 'flex', 
                  alignItems: 'center',
                  gap: '0.5rem',
                  marginBottom: '0.5rem'
                }}>
                  <div style={{ fontSize: '0.9rem', color: '#666' }}>
                    <strong>Confidence:</strong>
                  </div>
                  <div style={{ 
                    flex: 1,
                    height: '6px',
                    backgroundColor: '#e0e0e0',
                    borderRadius: '3px',
                    overflow: 'hidden'
                  }}>
                    <div style={{
                      width: `${(pred.confidence || 0.7) * 100}%`,
                      height: '100%',
                      backgroundColor: '#4caf50',
                      borderRadius: '3px'
                    }}></div>
                  </div>
                  <div style={{ fontSize: '0.9rem', fontWeight: 'bold' }}>
                    {(pred.confidence * 100).toFixed(0)}%
                  </div>
                </div>
                
                <div style={{ fontSize: '0.8rem', color: '#888', fontStyle: 'italic' }}>
                  ML Model: XGBoost
                </div>
              </div>
            );
          })}
        </div>
        
        {predictionData.some(p => p.type === 'mock') && (
          <div style={{
            marginTop: '1rem',
            padding: '0.75rem',
            backgroundColor: '#fff3e0',
            borderRadius: '6px',
            border: '1px solid #ffe0b2',
            fontSize: '0.85rem',
            color: '#ef6c00'
          }}>
            <strong>Note:</strong> Using simulated predictions. Real ML predictions will show when backend is fully connected.
          </div>
        )}
      </div>
    </div>
  );
};

export default AQIChart;