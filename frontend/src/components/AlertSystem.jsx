// src/components/AlertSystem.jsx
import React, { useState, useEffect } from 'react';
import axios from 'axios';

const AlertSystem = ({ city, currentAqi, threshold, onAlert }) => {
  const [email, setEmail] = useState('');
  const [alertThreshold, setAlertThreshold] = useState(threshold || 150);
  const [isSubscribed, setIsSubscribed] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [subscriptionInfo, setSubscriptionInfo] = useState(null);
  const [error, setError] = useState('');

  // API base URL
  const API_BASE_URL = 'http://localhost:5000'; 

  // Check if already subscribed on component mount
  useEffect(() => {
    const checkExistingSubscription = () => {
      const savedSubscription = localStorage.getItem(`aqi_alert_${city}`);
      if (savedSubscription) {
        try {
          const subscription = JSON.parse(savedSubscription);
          setEmail(subscription.email);
          setAlertThreshold(subscription.threshold || 150);
          setIsSubscribed(true);
          setSubscriptionInfo(subscription);
        } catch (e) {
          console.error('Error parsing saved subscription:', e);
        }
      }
    };

    if (city) {
      checkExistingSubscription();
    }
  }, [city]);

  const validateEmail = (email) => {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
  };

  const handleSubscribe = async (e) => {
    e.preventDefault();
    setError('');

    if (!email || !validateEmail(email)) {
      setError('Please enter a valid email address');
      return;
    }

    if (!city) {
      setError('City information is missing');
      return;
    }

    setIsLoading(true);

    try {
      const response = await axios.post(`${API_BASE_URL}/api/alerts/subscribe`, {
        email: email,
        city: city,
        threshold: alertThreshold
      }, {
        headers: {
          'Content-Type': 'application/json'
        }
      });

      console.log('Subscription response:', response.data);

      if (response.data.success || response.data.message) {
        setIsSubscribed(true);
        
        // Store subscription info
        const subscriptionData = {
          email: email,
          city: city,
          threshold: alertThreshold,
          ...response.data
        };
        
        setSubscriptionInfo(subscriptionData);
        
        // Save to localStorage
        localStorage.setItem(`aqi_alert_${city}`, JSON.stringify(subscriptionData));
        
        if (onAlert) onAlert();
        
        // Show success
        alert(`✅ ${response.data.message || 'Successfully subscribed to alerts!'}`);
        
        // Send test email immediately
        try {
          await axios.post(`${API_BASE_URL}/alerts/test-email`, {
            email: email,
            city: city,
            current_aqi: currentAqi,
            threshold: alertThreshold
          });
          console.log('Test email sent');
        } catch (emailError) {
          console.log('Test email not sent, but subscription saved');
        }
      } else {
        setError(response.data.error || 'Subscription failed. Please try again.');
      }
    } catch (err) {
      console.error('Subscription error:', err);
      const errorMsg = err.response?.data?.error || 
                      err.response?.data?.message || 
                      err.message || 
                      'Failed to subscribe. Please check your connection.';
      setError(errorMsg);
    } finally {
      setIsLoading(false);
    }
  };

  const handleUnsubscribe = async () => {
    if (!email || !city) {
      setError('Email or city information missing');
      return;
    }

    setIsLoading(true);
    
    try {
      const response = await axios.post(`${API_BASE_URL}/api/alerts/unsubscribe`, {
        email: email,
        city: city
      });

      if (response.data.success || response.data.message) {
        setIsSubscribed(false);
        setSubscriptionInfo(null);
        setEmail('');
        
        // Remove from localStorage
        localStorage.removeItem(`aqi_alert_${city}`);
        
        alert(`✅ ${response.data.message || 'Successfully unsubscribed!'}`);
      } else {
        setError('Unsubscribe failed. Please try again.');
      }
    } catch (err) {
      console.error('Unsubscribe error:', err);
      setError(err.response?.data?.error || 'Failed to unsubscribe. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSendTestAlert = async () => {
    if (!email || !city) {
      alert('Please subscribe first before sending test alert');
      return;
    }

    try {
      setIsLoading(true);
      const response = await axios.post(`${API_BASE_URL}/api/alerts/send-test`, {
        email: email,
        city: city,
        current_aqi: currentAqi,
        threshold: alertThreshold
      });

      if (response.data.success) {
        alert(`✅ Test alert email sent to ${email}! Check your inbox.`);
      } else {
        alert('Failed to send test email. Please check your email configuration.');
      }
    } catch (err) {
      console.error('Test alert error:', err);
      alert(err.response?.data?.error || 'Failed to send test email.');
    } finally {
      setIsLoading(false);
    }
  };

  const getAlertLevel = () => {
    if (currentAqi <= alertThreshold) return 'safe';
    if (currentAqi <= alertThreshold + 50) return 'warning';
    return 'danger';
  };

  const alertLevel = getAlertLevel();
  const isAboveThreshold = currentAqi > alertThreshold;

  return (
    <div className="alert-system">
      <div style={{ 
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
        gap: '2rem'
      }}>
        {/* Current Status */}
        <div style={{ 
          padding: '1.5rem',
          backgroundColor: isAboveThreshold ? '#fff3e0' : '#e8f5e9',
          borderRadius: '12px',
          border: `2px solid ${isAboveThreshold ? '#ff9800' : '#4caf50'}`
        }}>
          <h4 style={{ 
            marginBottom: '1rem',
            color: isAboveThreshold ? '#ef6c00' : '#2e7d32',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <span>📊</span> Current Status
          </h4>
          
          <div style={{ marginBottom: '1rem' }}>
            <div style={{ fontSize: '2rem', fontWeight: 'bold', marginBottom: '0.5rem' }}>
              {currentAqi} AQI
            </div>
            <div style={{ 
              display: 'inline-block',
              padding: '0.25rem 0.75rem',
              backgroundColor: isAboveThreshold ? '#ff9800' : '#4caf50',
              color: 'white',
              borderRadius: '20px',
              fontSize: '0.875rem',
              fontWeight: '500'
            }}>
              {isAboveThreshold ? '⚠️ ABOVE THRESHOLD' : '✅ BELOW THRESHOLD'}
            </div>
          </div>
          
          <p style={{ color: '#666' }}>
            Alert Threshold: <strong>{alertThreshold} AQI</strong>
          </p>
          <p style={{ color: '#666' }}>
            {isAboveThreshold 
              ? `Current AQI is ${currentAqi - alertThreshold} points above your threshold.`
              : `Current AQI is ${alertThreshold - currentAqi} points below your threshold.`
            }
          </p>
        </div>

        {/* Alert Settings */}
        <div style={{ 
          padding: '1.5rem',
          backgroundColor: 'white',
          borderRadius: '12px',
          border: '1px solid #e0e0e0',
          boxShadow: '0 2px 8px rgba(0,0,0,0.05)'
        }}>
          <h4 style={{ 
            marginBottom: '1rem',
            color: '#1976d2',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <span>⚙️</span> Alert Settings
          </h4>
          
          {error && (
            <div style={{
              padding: '0.75rem',
              backgroundColor: '#ffebee',
              color: '#c62828',
              borderRadius: '6px',
              marginBottom: '1rem',
              fontSize: '0.875rem'
            }}>
              ❌ {error}
            </div>
          )}
          
          {isSubscribed ? (
            <div style={{ textAlign: 'center', padding: '1rem 0' }}>
              <div style={{ fontSize: '2.5rem', marginBottom: '0.5rem' }}>✅</div>
              <h5 style={{ marginBottom: '0.5rem', color: '#2e7d32' }}>Subscribed to Alerts!</h5>
              <p style={{ color: '#666', marginBottom: '0.5rem' }}>
                <strong>Email:</strong> {email}
              </p>
              <p style={{ color: '#666', marginBottom: '1rem' }}>
                You'll receive email alerts for <strong>{city}</strong> when AQI exceeds <strong>{alertThreshold}</strong>.
              </p>
              
              <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
                <button
                  onClick={handleSendTestAlert}
                  disabled={isLoading}
                  style={{
                    flex: 1,
                    padding: '0.5rem',
                    backgroundColor: '#2196f3',
                    color: 'white',
                    border: 'none',
                    borderRadius: '6px',
                    cursor: 'pointer',
                    fontSize: '0.875rem'
                  }}
                >
                  📧 Send Test Email
                </button>
                <button
                  onClick={handleUnsubscribe}
                  disabled={isLoading}
                  style={{
                    flex: 1,
                    padding: '0.5rem',
                    backgroundColor: '#f5f5f5',
                    border: '1px solid #ddd',
                    borderRadius: '6px',
                    cursor: 'pointer',
                    fontSize: '0.875rem'
                  }}
                >
                  {isLoading ? 'Processing...' : 'Unsubscribe'}
                </button>
              </div>
              
              <p style={{ 
                fontSize: '0.75rem', 
                color: '#666', 
                marginTop: '0.5rem'
              }}>
                Last updated: {subscriptionInfo?.timestamp || 'Just now'}
              </p>
            </div>
          ) : (
            <form onSubmit={handleSubscribe}>
              <div style={{ marginBottom: '1rem' }}>
                <label style={{ 
                  display: 'block', 
                  marginBottom: '0.5rem',
                  fontWeight: '500',
                  color: '#555'
                }}>
                  Email Address
                </label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="sakshirane5767@gmail.com"
                  required
                  style={{
                    width: '100%',
                    padding: '0.75rem',
                    border: '1px solid #ddd',
                    borderRadius: '6px',
                    fontSize: '1rem'
                  }}
                />
              </div>
              
              <div style={{ marginBottom: '1.5rem' }}>
                <label style={{ 
                  display: 'block', 
                  marginBottom: '0.5rem',
                  fontWeight: '500',
                  color: '#555'
                }}>
                  Alert Threshold (AQI)
                </label>
                <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                  <input
                    type="range"
                    min="50"
                    max="300"
                    step="10"
                    value={alertThreshold}
                    onChange={(e) => setAlertThreshold(parseInt(e.target.value))}
                    style={{ flex: 1 }}
                  />
                  <span style={{ 
                    minWidth: '3rem',
                    fontWeight: 'bold',
                    color: '#1976d2'
                  }}>
                    {alertThreshold}
                  </span>
                </div>
                <div style={{ 
                  display: 'flex', 
                  justifyContent: 'space-between',
                  marginTop: '0.25rem',
                  fontSize: '0.875rem',
                  color: '#666'
                }}>
                  <span>50 (Good)</span>
                  <span>150 (Sensitive Groups)</span>
                  <span>300 (Hazardous)</span>
                </div>
              </div>
              
              <button
                type="submit"
                disabled={isLoading}
                style={{
                  width: '100%',
                  padding: '0.875rem',
                  backgroundColor: '#1976d2',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  fontSize: '1rem',
                  fontWeight: '500',
                  cursor: 'pointer',
                  opacity: isLoading ? 0.7 : 1
                }}
              >
                {isLoading ? 'Subscribing...' : 'Subscribe to Alerts'}
              </button>
              
              <p style={{ 
                fontSize: '0.75rem', 
                color: '#666', 
                marginTop: '1rem',
                textAlign: 'center'
              }}>
                You'll receive email alerts when AQI exceeds {alertThreshold}
              </p>
            </form>
          )}
        </div>
      </div>
    </div>
  );
};

export default AlertSystem;