// src/components/LandingPage.jsx
import React from 'react';
import './LandingPage.css';

const LandingPage = ({ onAuthClick }) => {
  return (
    <div className="landing-page">
      {/* Hero Section */}
      <div className="hero-section">
        <div className="container">
          <div className="hero-content">
            <h1>🌤️ Air Quality Index Predictor</h1>
            <h2>Real-time AQI Monitoring & Prediction for Indian Cities</h2>
            <p className="hero-description">
              Get accurate air quality predictions, health advisories, and personalized alerts 
              for your city. Stay informed, stay healthy.
            </p>
            
            <div className="hero-features">
              <div className="feature">
                <div className="feature-icon">📊</div>
                <h3>Real-time AQI</h3>
                <p>Live air quality data from OpenWeather API</p>
              </div>
              <div className="feature">
                <div className="feature-icon">🤖</div>
                <h3>AI Predictions</h3>
                <p>XGBoost ML model for 3-day AQI forecasts</p>
              </div>
              <div className="feature">
                <div className="feature-icon">🏥</div>
                <h3>Health Advisories</h3>
                <p>Personalized health recommendations</p>
              </div>
              <div className="feature">
                <div className="feature-icon">🔔</div>
                <h3>Smart Alerts</h3>
                <p>Email alerts when AQI crosses thresholds</p>
              </div>
            </div>
            
            <div className="cta-buttons">
              <button 
                className="btn-primary"
                onClick={() => onAuthClick('signup')}
              >
                Get Started Free
              </button>
              <button 
                className="btn-secondary"
                onClick={() => onAuthClick('login')}
              >
                Sign In
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* How It Works Section */}
      <div className="how-it-works">
        <div className="container">
          <h2>How It Works</h2>
          <div className="steps">
            <div className="step">
              <div className="step-number">1</div>
              <h3>Sign Up</h3>
              <p>Create your free account in 30 seconds</p>
            </div>
            <div className="step">
              <div className="step-number">2</div>
              <h3>Choose Your City</h3>
              <p>Select from 25+ Indian cities</p>
            </div>
            <div className="step">
              <div className="step-number">3</div>
              <h3>Get Predictions</h3>
              <p>View real-time AQI and 3-day forecasts</p>
            </div>
            <div className="step">
              <div className="step-number">4</div>
              <h3>Stay Protected</h3>
              <p>Receive alerts and health recommendations</p>
            </div>
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="landing-footer">
        <div className="container">
          <p>© 2024 AQI Prediction System | Built with Flask, React & XGBoost</p>
        </div>
      </footer>
    </div>
  );
};

export default LandingPage;