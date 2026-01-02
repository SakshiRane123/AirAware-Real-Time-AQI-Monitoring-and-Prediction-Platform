// src/components/UserNav.jsx
import React, { useState } from 'react';
import './UserNav.css';

const UserNav = ({ user, onLogout }) => {
  const [showMenu, setShowMenu] = useState(false);

  if (!user) {
    return (
      <div className="auth-buttons">
        <button className="btn-login" onClick={() => {/* Open login modal */}}>
          Sign In
        </button>
        <button className="btn-signup" onClick={() => {/* Open signup modal */}}>
          Sign Up
        </button>
      </div>
    );
  }

  return (
    <div className="user-nav">
      <div 
        className="user-avatar" 
        onClick={() => setShowMenu(!showMenu)}
        title={user.name || user.email}
      >
        {user.name ? user.name.charAt(0).toUpperCase() : user.email.charAt(0).toUpperCase()}
      </div>

      {showMenu && (
        <div className="user-dropdown">
          <div className="user-info">
            <div className="user-name">{user.name || 'User'}</div>
            <div className="user-email">{user.email}</div>
          </div>
          
          <div className="dropdown-divider"></div>
          
          <button className="dropdown-item" onClick={() => {/* Navigate to profile */}}>
            👤 My Profile
          </button>
          <button className="dropdown-item" onClick={() => {/* Navigate to settings */}}>
            ⚙️ Settings
          </button>
          <button className="dropdown-item" onClick={() => {/* Navigate to my alerts */}}>
            🔔 My Alerts
          </button>
          
          <div className="dropdown-divider"></div>
          
          <button className="dropdown-item logout" onClick={onLogout}>
            🚪 Logout
          </button>
        </div>
      )}

      {showMenu && (
        <div className="dropdown-backdrop" onClick={() => setShowMenu(false)} />
      )}
    </div>
  );
};

export default UserNav;