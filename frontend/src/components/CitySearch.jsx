// src/components/CitySearch.jsx - FIXED VERSION
import React, { useState } from 'react';

const CitySearch = ({ cities, onCityChange, currentCity }) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [showResults, setShowResults] = useState(false);

  // SAFE coordinate formatting function
  const formatCoordinate = (coord) => {
    if (coord === null || coord === undefined || coord === '') {
      return '0.00';
    }
    const num = parseFloat(coord);
    return isNaN(num) ? '0.00' : num.toFixed(2);
  };

  const filteredCities = cities.filter(city => {
    if (!searchTerm) return false;
    const searchLower = searchTerm.toLowerCase();
    return (
      (city.name && city.name.toLowerCase().includes(searchLower)) ||
      (city.state && city.state.toLowerCase().includes(searchLower))
    );
  }).slice(0, 8);  // Show up to 8 results

  const popularCities = ['Delhi', 'Mumbai', 'Bangalore', 'Chennai', 'Kolkata'];

  return (
    <div className="city-search-container">
      <h3 className="search-title">🔍 Search City</h3>
      
      <div className="search-input-container">
        <div className="search-icon">📍</div>
        <input
          type="text"
          placeholder="Type to search Indian cities... (e.g., Pune, Delhi)"
          value={searchTerm}
          onChange={(e) => {
            setSearchTerm(e.target.value);
            setShowResults(true);
          }}
          onFocus={() => setShowResults(true)}
          onBlur={() => setTimeout(() => setShowResults(false), 200)}
          onKeyPress={(e) => {
            // If Enter is pressed and there are results, select first one
            if (e.key === 'Enter' && filteredCities.length > 0) {
              onCityChange(filteredCities[0].name);
              setSearchTerm('');
              setShowResults(false);
            }
          }}
          className="search-input"
        />
      </div>

      {/* Search Results Dropdown */}
      {searchTerm && showResults && filteredCities.length > 0 && (
        <div className="search-results-dropdown">
          {filteredCities.map(city => (
            <div
              key={city.id || city.name}
              className={`search-result-item ${currentCity === city.name ? 'selected' : ''}`}
              onClick={() => {
                onCityChange(city.name);
                setSearchTerm('');
                setShowResults(false);
              }}
            >
              <div className="city-info">
                <div className="city-name">{city.name}, {city.state || 'India'}</div>
                <div className="city-details">
                  {city.country || 'India'} • {formatCoordinate(city.latitude)}°, {formatCoordinate(city.longitude)}°
                </div>
              </div>
              {currentCity === city.name && (
                <div className="current-indicator">✓</div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Popular Cities */}
      <div className="popular-cities-section">
        <p className="popular-label">Popular Cities:</p>
        <div className="city-chips-container">
          {popularCities.map(cityName => {
            const city = cities.find(c => c.name === cityName);
            if (!city) return null;
            
            return (
              <button
                key={city.id || city.name}
                className={`city-chip ${currentCity === city.name ? 'active' : ''}`}
                onClick={() => onCityChange(city.name)}
              >
                <span className="chip-icon">📍</span>
                {city.name}
              </button>
            );
          })}
        </div>
      </div>

      {/* City Info */}
      <div className="city-info-footer">
        <div className="city-count">
          {cities.length} cities available
        </div>
        <div className="current-city">
          Currently viewing: <strong>{currentCity || 'None selected'}</strong>
        </div>
      </div>

      <style jsx>{`
        .city-search-container {
          padding: 1.5rem;
          background: white;
          border-radius: 12px;
          box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
          margin-bottom: 2rem;
        }
        
        .search-title {
          color: #1976d2;
          margin-bottom: 1.5rem;
          font-size: 1.3rem;
          display: flex;
          alignItems: center;
          gap: 0.5rem;
        }
        
        .search-input-container {
          position: relative;
          margin-bottom: 1rem;
        }
        
        .search-icon {
          position: absolute;
          left: 1rem;
          top: 50%;
          transform: translateY(-50%);
          font-size: 1.2rem;
          color: #666;
        }
        
        .search-input {
          width: 100%;
          padding: 0.875rem 1rem 0.875rem 3rem;
          border: 2px solid #e0e0e0;
          border-radius: 8px;
          font-size: 1rem;
          transition: all 0.3s ease;
          background: #f8f9fa;
        }
        
        .search-input:focus {
          outline: none;
          border-color: #1976d2;
          background: white;
          box-shadow: 0 0 0 3px rgba(25, 118, 210, 0.1);
        }
        
        .search-results-dropdown {
          position: absolute;
          top: 100%;
          left: 0;
          right: 0;
          background: white;
          border: 2px solid #1976d2;
          border-radius: 8px;
          margin-top: 0.5rem;
          max-height: 300px;
          overflow-y: auto;
          z-index: 1000;
          box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
        }
        
        .search-result-item {
          padding: 1rem;
          cursor: pointer;
          border-bottom: 1px solid #f0f0f0;
          transition: all 0.2s ease;
          display: flex;
          justify-content: space-between;
          align-items: center;
        }
        
        .search-result-item:hover {
          background: #f5f9ff;
        }
        
        .search-result-item.selected {
          background: #e3f2fd;
        }
        
        .city-info {
          flex: 1;
        }
        
        .city-name {
          font-weight: 600;
          color: #333;
          margin-bottom: 0.25rem;
        }
        
        .city-details {
          font-size: 0.85rem;
          color: #666;
        }
        
        .current-indicator {
          color: #1976d2;
          font-weight: bold;
          font-size: 1.2rem;
        }
        
        .popular-cities-section {
          margin-top: 1.5rem;
          padding-top: 1.5rem;
          border-top: 1px solid #eee;
        }
        
        .popular-label {
          color: #666;
          margin-bottom: 0.75rem;
          font-size: 0.9rem;
        }
        
        .city-chips-container {
          display: flex;
          flex-wrap: wrap;
          gap: 0.75rem;
        }
        
        .city-chip {
          padding: 0.625rem 1.25rem;
          background: #f0f7ff;
          border: 1px solid #bbdefb;
          border-radius: 25px;
          cursor: pointer;
          font-size: 0.9rem;
          font-weight: 500;
          color: #1976d2;
          transition: all 0.3s ease;
          display: flex;
          align-items: center;
          gap: 0.5rem;
          border: none;
          outline: none;
        }
        
        .city-chip:hover {
          background: #e3f2fd;
          transform: translateY(-2px);
          box-shadow: 0 4px 8px rgba(25, 118, 210, 0.15);
        }
        
        .city-chip.active {
          background: #1976d2;
          color: white;
          border-color: #1976d2;
        }
        
        .chip-icon {
          font-size: 0.9rem;
        }
        
        .city-info-footer {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-top: 1.5rem;
          padding-top: 1rem;
          border-top: 1px dashed #ddd;
          font-size: 0.85rem;
          color: #666;
        }
        
        .city-count {
          background: #f5f5f5;
          padding: 0.25rem 0.75rem;
          border-radius: 12px;
        }
        
        .current-city strong {
          color: #1976d2;
        }
        
        /* Responsive */
        @media (max-width: 768px) {
          .city-search-container {
            padding: 1rem;
          }
          
          .city-chips-container {
            justify-content: center;
          }
          
          .city-info-footer {
            flex-direction: column;
            gap: 0.5rem;
            text-align: center;
          }
        }
      `}</style>
    </div>
  );
};

export default CitySearch;