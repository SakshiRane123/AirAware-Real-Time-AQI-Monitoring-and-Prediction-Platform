// src/components/LoadingSpinner.jsx - SIMPLIFIED NO MUI
import React from 'react';

const LoadingSpinner = () => {
  return (
    <div className="loading-container">
      <div className="spinner-container">
        <div className="spinner"></div>
        <div className="spinner-ring"></div>
      </div>
      
      <div className="loading-content">
        <div className="loading-icon">🌤️</div>
        <h3>Fetching AQI Data...</h3>
        <p>Loading real-time air quality information from sensors</p>
        
        <div className="loading-progress">
          <div className="progress-bar">
            <div className="progress-fill"></div>
          </div>
          <div className="progress-text">Processing atmospheric data...</div>
        </div>
      </div>
      
      <style jsx>{`
        .loading-container {
          display: flex;
          flex-direction: column;
          justify-content: center;
          align-items: center;
          min-height: 500px;
          gap: 3rem;
          padding: 2rem;
          background: white;
          border-radius: 12px;
          box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        }
        
        .spinner-container {
          position: relative;
          width: 100px;
          height: 100px;
        }
        
        .spinner {
          width: 100px;
          height: 100px;
          border: 4px solid rgba(25, 118, 210, 0.1);
          border-top: 4px solid #1976d2;
          border-radius: 50%;
          animation: spin 1.5s linear infinite;
          position: absolute;
          top: 0;
          left: 0;
        }
        
        .spinner-ring {
          width: 100px;
          height: 100px;
          border: 4px solid transparent;
          border-top: 4px solid rgba(25, 118, 210, 0.3);
          border-radius: 50%;
          animation: spin 2s linear infinite reverse;
          position: absolute;
          top: 0;
          left: 0;
        }
        
        .loading-content {
          text-align: center;
          max-width: 400px;
        }
        
        .loading-icon {
          font-size: 4rem;
          margin-bottom: 1.5rem;
          animation: float 3s ease-in-out infinite;
          display: inline-block;
        }
        
        h3 {
          color: #333;
          margin-bottom: 0.75rem;
          font-size: 1.5rem;
        }
        
        p {
          color: #666;
          margin-bottom: 2rem;
          line-height: 1.5;
        }
        
        .loading-progress {
          width: 100%;
          margin-top: 2rem;
        }
        
        .progress-bar {
          height: 6px;
          background: #f0f0f0;
          border-radius: 3px;
          overflow: hidden;
          margin-bottom: 0.75rem;
        }
        
        .progress-fill {
          height: 100%;
          background: linear-gradient(90deg, #1976d2, #2196f3);
          width: 65%;
          border-radius: 3px;
          animation: progress 2s ease-in-out infinite;
        }
        
        .progress-text {
          color: #666;
          font-size: 0.9rem;
        }
        
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
        
        @keyframes float {
          0%, 100% { transform: translateY(0px) rotate(0deg); }
          33% { transform: translateY(-10px) rotate(5deg); }
          66% { transform: translateY(-5px) rotate(-5deg); }
        }
        
        @keyframes progress {
          0%, 100% { width: 30%; }
          50% { width: 70%; }
        }
        
        /* Responsive */
        @media (max-width: 768px) {
          .loading-container {
            min-height: 400px;
            padding: 1.5rem;
            gap: 2rem;
          }
          
          .spinner-container {
            width: 80px;
            height: 80px;
          }
          
          .spinner, .spinner-ring {
            width: 80px;
            height: 80px;
          }
          
          .loading-icon {
            font-size: 3rem;
          }
          
          h3 {
            font-size: 1.3rem;
          }
        }
      `}</style>
    </div>
  );
};

export default LoadingSpinner;