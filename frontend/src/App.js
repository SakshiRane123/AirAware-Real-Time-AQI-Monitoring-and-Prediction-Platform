// src/App.js - CORRECTED VERSION
import React, { useState, useEffect, useCallback } from 'react';
import './styles/App.css';
import Navbar from './components/Navbar';
import AuthModal from './components/AuthModal'; 
import LandingPage from './components/LandingPage'; // Make sure this is imported
import CitySearch from './components/CitySearch';
import AQIDisplay from './components/AQIDisplay';
import AQIChart from './components/AQIChart';
import HealthAdvice from './components/HealthAdvice';
import AlertSystem from './components/AlertSystem';
import LoadingSpinner from './components/LoadingSpinner';
import { fetchCities, fetchCurrentAQI, fetchAQIHistory, fetchPredictions } from './services/api';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState(null);
  const [city, setCity] = useState('Delhi');
  const [citiesList, setCitiesList] = useState([]);
  const [aqiData, setAqiData] = useState(null);
  const [historyData, setHistoryData] = useState([]);
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [notification, setNotification] = useState({ show: false, message: '', type: 'info' });
  const [activeSection, setActiveSection] = useState('current-aqi');
  const [showAuthModal, setShowAuthModal] = useState(null);

  // Check authentication on mount
  useEffect(() => {
    const token = localStorage.getItem('token');
    const savedUser = localStorage.getItem('user');
    
    if (token && savedUser) {
      setIsAuthenticated(true);
      setUser(JSON.parse(savedUser));
      
      // Verify token with backend
      verifyToken(token);
    }
  }, []);

  const verifyToken = async (token) => {
    try {
      const response = await fetch('http://localhost:5000/api/auth/verify', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      
      if (!data.valid) {
        // Token invalid, logout
        handleLogout();
      }
    } catch (error) {
      console.error('Token verification failed:', error);
    }
  };

  const handleAuthSuccess = (userData) => {
    setIsAuthenticated(true);
    setUser(userData);
    setShowAuthModal(null);
    showNotification(`Welcome ${userData.name || userData.email}!`, 'success');
    
    // Load data after successful auth
    loadInitialData();
  };
  
  const handleLogout = async () => {
    try {
      const token = localStorage.getItem('token');
      await fetch('http://localhost:5000/api/auth/logout', {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
      });
    } catch (error) {
      console.error('Logout error:', error);
    }
    
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setIsAuthenticated(false);
    setUser(null);
    setAqiData(null);
    setCitiesList([]);
    setPredictions([]);
    setHistoryData([]);
    showNotification('Logged out successfully', 'info');
  };

  // Load data functions
  const loadInitialData = useCallback(async () => {
    if (!isAuthenticated) return;
    
    try {
      const cities = await fetchCities();
      setCitiesList(cities);
    } catch (err) {
      console.error('Error loading cities:', err);
      showNotification('Error loading cities list', 'error');
    }
  }, [isAuthenticated]);

  const loadCityData = useCallback(async (cityName) => {
    if (!isAuthenticated) return;
    
    setLoading(true);
    setError(null);
    
    try {
      const [current, history, predictionsData] = await Promise.all([
        fetchCurrentAQI(cityName),
        fetchAQIHistory(cityName),
        fetchPredictions(cityName)
      ]);
      
      setAqiData(current);
      setHistoryData(history);
      setPredictions(predictionsData);
      
      if (current.data_source && current.data_source.includes('Mock')) {
        showNotification('Using mock data. Backend might be down.', 'warning');
      }
      
      console.log('📊 Data loaded:', {
        current: current.aqi,
        historyLength: history.length,
        predictionsLength: predictionsData.length
      });
      
    } catch (err) {
      const errorMsg = err.response?.data?.error || err.message || 'Failed to fetch data. Please try again.';
      setError(errorMsg);
      showNotification(errorMsg, 'error');
      console.error('Load error:', err);
    } finally {
      setLoading(false);
    }
  }, [isAuthenticated]);

  const showNotification = (message, type = 'info') => {
    setNotification({ show: true, message, type });
    setTimeout(() => {
      setNotification({ ...notification, show: false });
    }, 3000);
  };

  // Load data when authenticated
  useEffect(() => {
    if (isAuthenticated) {
      loadInitialData();
    }
  }, [isAuthenticated, loadInitialData]);

  useEffect(() => {
    if (isAuthenticated && city) {
      loadCityData(city);
    }
  }, [isAuthenticated, city, loadCityData]);

  const handleCityChange = (newCity) => {
    setCity(newCity);
    showNotification(`Loading data for ${newCity}...`, 'info');
  };

  // Scroll to section
  const scrollToSection = (sectionId) => {
    const element = document.getElementById(sectionId);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth', block: 'start' });
      setActiveSection(sectionId);
    }
  };

  // If NOT authenticated, show Landing Page
  if (!isAuthenticated) {
    return (
      <>
        <LandingPage onAuthClick={(type) => setShowAuthModal(type)} />
        
        {showAuthModal && (
          <AuthModal
            isOpen={!!showAuthModal}
            type={showAuthModal}
            onClose={() => setShowAuthModal(null)}
            onAuthSuccess={handleAuthSuccess}
          />
        )}
        
        {notification.show && (
          <div className={`notification ${notification.type} fade-in`}>
            {notification.message}
          </div>
        )}
      </>
    );
  }

  // If authenticated, show Dashboard
  return (
    <div className="App">
      {/* Navbar for authenticated users */}
      <Navbar 
        activeSection={activeSection} 
        setActiveSection={setActiveSection}
        user={user}
        isAuthenticated={isAuthenticated} // ✅ ADDED THIS
        onAuthClick={(type) => setShowAuthModal(type)}
        onLogout={handleLogout}
      />

      {/* Dashboard content */}
      <header className="app-header">
        <div className="container">
          <h1>🌤️ Air Quality Index Predictor</h1>
          <p>Real-time AQI monitoring and prediction for Indian cities</p>
        </div>
      </header>

      <main className="app-main">
        <div className="container">
          {/* City Search */}
          <div className="dashboard-section fade-in" style={{ marginTop: '1rem' }}>
            <CitySearch 
              cities={citiesList} 
              onCityChange={handleCityChange} 
              currentCity={city}
            />
          </div>

          {/* Error Message */}
          {error && (
            <div className="error-message fade-in">
              <div className="alert error">{error}</div>
            </div>
          )}

          {/* Notification */}
          {notification.show && (
            <div className={`notification ${notification.type} fade-in`}>
              {notification.message}
            </div>
          )}

          {/* Loading Spinner */}
          {loading ? (
            <LoadingSpinner />
          ) : aqiData ? (
            <>
              {/* Current AQI Display */}
              <section id="current-aqi">
                <div className="section-header" style={{ 
                  display: 'flex', 
                  justifyContent: 'space-between', 
                  alignItems: 'center',
                  marginBottom: '1rem'
                }}>
                  <h2 style={{ color: '#1976d2', margin: 0 }}>📊 Current AQI</h2>
                  <button 
                    onClick={() => scrollToSection('aqi-trends')}
                    style={{
                      padding: '0.5rem 1rem',
                      backgroundColor: '#f5f5f5',
                      border: '1px solid #ddd',
                      borderRadius: '6px',
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.5rem'
                    }}
                  >
                    Next: AQI Trends →
                  </button>
                </div>
                <div className="fade-in">
                  <AQIDisplay data={aqiData} />
                </div>
              </section>

              {/* Charts Section */}
              <section id="aqi-trends">
                <div className="section-header" style={{ 
                  display: 'flex', 
                  justifyContent: 'space-between', 
                  alignItems: 'center',
                  marginBottom: '1rem'
                }}>
                  <h2 style={{ color: '#1976d2', margin: 0 }}>📈 AQI Trends & Predictions</h2>
                  <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <button 
                      onClick={() => scrollToSection('current-aqi')}
                      style={{
                        padding: '0.5rem 1rem',
                        backgroundColor: '#f5f5f5',
                        border: '1px solid #ddd',
                        borderRadius: '6px',
                        cursor: 'pointer'
                      }}
                    >
                      ← Previous
                    </button>
                    <button 
                      onClick={() => scrollToSection('health-advice')}
                      style={{
                        padding: '0.5rem 1rem',
                        backgroundColor: '#f5f5f5',
                        border: '1px solid #ddd',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.5rem'
                      }}
                    >
                      Next: Health →
                    </button>
                  </div>
                </div>
                <div className="charts-container fade-in">
                  <AQIChart 
                    history={historyData} 
                    predictions={predictions}
                    city={city}
                  />
                </div>
              </section>

              {/* Health Advice */}
              <section id="health-advice">
                <div className="section-header" style={{ 
                  display: 'flex', 
                  justifyContent: 'space-between', 
                  alignItems: 'center',
                  marginBottom: '1rem'
                }}>
                  <h2 style={{ color: '#1976d2', margin: 0 }}>🏥 Health Advisory</h2>
                  <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <button 
                      onClick={() => scrollToSection('aqi-trends')}
                      style={{
                        padding: '0.5rem 1rem',
                        backgroundColor: '#f5f5f5',
                        border: '1px solid #ddd',
                        borderRadius: '6px',
                        cursor: 'pointer'
                      }}
                    >
                      ← Previous
                    </button>
                    <button 
                      onClick={() => scrollToSection('alert-system')}
                      style={{
                        padding: '0.5rem 1rem',
                        backgroundColor: '#f5f5f5',
                        border: '1px solid #ddd',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.5rem'
                      }}
                    >
                      Next: Alerts →
                    </button>
                  </div>
                </div>
                <div className="dashboard-section fade-in">
                  <HealthAdvice data={aqiData.health_advisory} aqi={aqiData.aqi} />
                </div>
              </section>

              {/* Alert System */}
              <section id="alert-system">
                <div className="section-header" style={{ 
                  display: 'flex', 
                  justifyContent: 'space-between', 
                  alignItems: 'center',
                  marginBottom: '1rem'
                }}>
                  <h2 style={{ color: '#1976d2', margin: 0 }}>🔔 Alert System</h2>
                  <button 
                    onClick={() => scrollToSection('health-advice')}
                    style={{
                      padding: '0.5rem 1rem',
                      backgroundColor: '#f5f5f5',
                      border: '1px solid #ddd',
                      borderRadius: '6px',
                      cursor: 'pointer'
                    }}
                  >
                    ← Previous
                  </button>
                </div>
                <div className="dashboard-section fade-in">
                  <AlertSystem 
                    city={city} 
                    currentAqi={aqiData.aqi} 
                    threshold={150}
                    onAlert={() => showNotification('Alert settings saved!', 'success')}
                  />
                </div>
              </section>

              {/* Data Source Info */}
              {aqiData.data_source && (
                <div className="dashboard-section fade-in" style={{ 
                  marginTop: '2rem', 
                  backgroundColor: '#f8f9fa',
                  textAlign: 'center'
                }}>
                  <p style={{ color: '#666', fontSize: '0.9rem' }}>
                    <strong>Data Source:</strong> {aqiData.data_source} | 
                    <strong> Data Quality:</strong> {aqiData.data_quality || 'real-time'} | 
                    <strong> Last Updated:</strong> {new Date(aqiData.timestamp).toLocaleTimeString()}
                  </p>
                </div>
              )}
            </>
          ) : (
            <div className="no-data fade-in">
              <h3>Loading AQI Data...</h3>
              <p>Please wait while we fetch the latest information</p>
            </div>
          )}
        </div>
      </main>

      <footer className="app-footer">
        <div className="container">
          <p>© 2024 AQI Prediction System | Real-time Air Quality Monitoring</p>
        </div>
      </footer>

      {/* Auth Modal (for profile updates, etc.) */}
      {showAuthModal && (
        <AuthModal
          isOpen={!!showAuthModal}
          type={showAuthModal}
          onClose={() => setShowAuthModal(null)}
          onAuthSuccess={handleAuthSuccess}
        />
      )}
    </div>
  );
}

export default App;