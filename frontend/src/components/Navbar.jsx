import React, { useState, useEffect } from 'react';

// ✅ UPDATE: Accept isAuthenticated prop
const Navbar = ({ activeSection, setActiveSection, user, onAuthClick, onLogout, isAuthenticated }) => {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [showUserMenu, setShowUserMenu] = useState(false);

  const navItems = [
    { id: 'current-aqi', label: 'Current AQI', icon: '📊' },
    { id: 'aqi-trends', label: 'AQI Trends', icon: '📈' },
    { id: 'health-advice', label: 'Health', icon: '🏥' },
    { id: 'alert-system', label: 'Alerts', icon: '🔔' },
  ];

  const handleNavClick = (sectionId) => {
    setActiveSection(sectionId);
    const element = document.getElementById(sectionId);
    if (element) {
      const headerOffset = 80;
      const elementPosition = element.getBoundingClientRect().top;
      const offsetPosition = elementPosition + window.pageYOffset - headerOffset;
      
      window.scrollTo({
        top: offsetPosition,
        behavior: 'smooth'
      });
    }
  };

  // ✅ UPDATE: Use onLogout prop
  const handleLogout = () => {
    onLogout(); // Call parent function
    setShowUserMenu(false);
  };

  // User avatar component - ONLY for authenticated users
  const UserMenu = () => {
    if (!user) return null;

    return (
      <div style={{ position: 'relative' }}>
        <button
          onClick={() => setShowUserMenu(!showUserMenu)}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            background: 'none',
            border: 'none',
            cursor: 'pointer',
            padding: '0.5rem',
            borderRadius: '50%',
            transition: 'all 0.3s ease'
          }}
        >
          <div style={{
            width: '40px',
            height: '40px',
            background: 'linear-gradient(135deg, #1976d2 0%, #0d47a1 100%)',
            borderRadius: '50%',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: 'white',
            fontWeight: 'bold',
            fontSize: '1.1rem'
          }}>
            {user.name ? user.name.charAt(0).toUpperCase() : user.email.charAt(0).toUpperCase()}
          </div>
        </button>

        {showUserMenu && (
          <>
            <div
              style={{
                position: 'absolute',
                top: 'calc(100% + 10px)',
                right: 0,
                background: 'white',
                borderRadius: '12px',
                boxShadow: '0 10px 40px rgba(0, 0, 0, 0.15)',
                width: '250px',
                zIndex: 1001,
                border: '1px solid #e0e0e0',
                animation: 'fadeInDown 0.2s ease'
              }}
            >
              {/* User info */}
              <div style={{ padding: '1rem', borderBottom: '1px solid #eee' }}>
                <div style={{ fontWeight: '600', color: '#333', marginBottom: '0.25rem' }}>
                  {user.name || 'User'}
                </div>
                <div style={{ fontSize: '0.85rem', color: '#666' }}>
                  {user.email}
                </div>
              </div>

              {/* Menu items */}
              <div style={{ padding: '0.5rem 0' }}>
                <button
                  onClick={() => {
                    setShowUserMenu(false);
                    alert('Profile page coming soon!');
                  }}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.75rem',
                    width: '100%',
                    padding: '0.75rem 1rem',
                    background: 'none',
                    border: 'none',
                    textAlign: 'left',
                    cursor: 'pointer',
                    fontSize: '0.9rem',
                    color: '#333',
                    transition: 'all 0.2s ease'
                  }}
                >
                  <span>👤</span> My Profile
                </button>

                <button
                  onClick={() => {
                    setShowUserMenu(false);
                    alert('Settings page coming soon!');
                  }}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.75rem',
                    width: '100%',
                    padding: '0.75rem 1rem',
                    background: 'none',
                    border: 'none',
                    textAlign: 'left',
                    cursor: 'pointer',
                    fontSize: '0.9rem',
                    color: '#333',
                    transition: 'all 0.2s ease'
                  }}
                >
                  <span>⚙️</span> Settings
                </button>

                <div style={{ height: '1px', background: '#eee', margin: '0.5rem 0' }}></div>

                <button
                  onClick={handleLogout}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.75rem',
                    width: '100%',
                    padding: '0.75rem 1rem',
                    background: 'none',
                    border: 'none',
                    textAlign: 'left',
                    cursor: 'pointer',
                    fontSize: '0.9rem',
                    color: '#f44336',
                    transition: 'all 0.2s ease'
                  }}
                >
                  <span>🚪</span> Logout
                </button>
              </div>
            </div>
            
            {/* Backdrop to close menu when clicking outside */}
            <div
              onClick={() => setShowUserMenu(false)}
              style={{
                position: 'fixed',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                zIndex: 1000
              }}
            />
          </>
        )}
      </div>
    );
  };

  // Auth buttons component - ONLY for unauthenticated users
  const AuthButtons = () => {
    return (
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
        <button
          onClick={() => onAuthClick('login')}
          style={{
            padding: '0.5rem 1.25rem',
            background: 'transparent',
            color: '#1976d2',
            border: '2px solid #1976d2',
            borderRadius: '8px',
            cursor: 'pointer',
            fontSize: '0.9rem',
            fontWeight: '500',
            transition: 'all 0.3s ease',
            ':hover': {
              backgroundColor: '#f0f7ff'
            }
          }}
        >
          Sign In
        </button>
        <button
          onClick={() => onAuthClick('signup')}
          style={{
            padding: '0.5rem 1.25rem',
            background: 'linear-gradient(135deg, #1976d2 0%, #0d47a1 100%)',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            fontSize: '0.9rem',
            fontWeight: '500',
            transition: 'all 0.3s ease',
            ':hover': {
              transform: 'translateY(-2px)',
              boxShadow: '0 5px 15px rgba(25, 118, 210, 0.3)'
            }
          }}
        >
          Sign Up
        </button>
      </div>
    );
  };

  // ✅ ADD: Logo component
  const Logo = () => (
    <div style={{
      display: 'flex',
      alignItems: 'center',
      gap: '0.5rem',
      cursor: 'pointer'
    }} onClick={() => {
      if (isAuthenticated) {
        window.scrollTo({ top: 0, behavior: 'smooth' });
      } else {
        window.location.reload(); // Or go to landing page
      }
    }}>
      <div style={{
        width: '32px',
        height: '32px',
        backgroundColor: '#1976d2',
        borderRadius: '8px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: 'white',
        fontWeight: 'bold',
        fontSize: '1.2rem'
      }}>
        🌤️
      </div>
      <div>
        <div style={{
          fontWeight: 'bold',
          color: '#1976d2',
          fontSize: '1.1rem'
        }}>
          AQI Predictor
        </div>
        <div style={{
          fontSize: '0.75rem',
          color: '#666'
        }}>
          Real-time Air Quality
        </div>
      </div>
    </div>
  );

  return (
    <>
      <nav style={{
        position: 'sticky',
        top: 0,
        zIndex: 1000,
        backgroundColor: 'white',
        boxShadow: '0 2px 10px rgba(0, 0, 0, 0.1)',
        borderBottom: '1px solid #e0e0e0'
      }}>
        <div style={{
          maxWidth: '1200px',
          margin: '0 auto',
          padding: '0 1rem'
        }}>
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            height: '64px'
          }}>
            {/* Logo - Always shown */}
            <Logo />

            {/* Desktop Navigation - CONDITIONAL */}
            <div style={{
              display: 'flex',
              alignItems: 'center',
              gap: '1.5rem'
            }}>
              {/* ✅ SHOW navigation items ONLY when authenticated */}
              {isAuthenticated ? (
                <>
                  {navItems.map((item) => (
                    <button
                      key={item.id}
                      onClick={() => handleNavClick(item.id)}
                      style={{
                        padding: '0.75rem 1.25rem',
                        borderRadius: '8px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.5rem',
                        backgroundColor: activeSection === item.id ? '#e3f2fd' : 'transparent',
                        color: activeSection === item.id ? '#1976d2' : '#555',
                        fontWeight: activeSection === item.id ? '600' : '500',
                        transition: 'all 0.3s ease',
                        border: activeSection === item.id ? '1px solid #bbdefb' : '1px solid transparent',
                        outline: 'none',
                        fontSize: '0.9rem',
                        fontFamily: 'inherit'
                      }}
                      onMouseEnter={(e) => {
                        if (activeSection !== item.id) {
                          e.currentTarget.style.backgroundColor = '#f5f5f5';
                          e.currentTarget.style.transform = 'translateY(-2px)';
                        }
                      }}
                      onMouseLeave={(e) => {
                        if (activeSection !== item.id) {
                          e.currentTarget.style.backgroundColor = 'transparent';
                          e.currentTarget.style.transform = 'translateY(0)';
                        }
                      }}
                    >
                      <span style={{ fontSize: '1rem' }}>{item.icon}</span>
                      {item.label}
                    </button>
                  ))}
                  
                  {/* User Menu for authenticated users */}
                  <UserMenu />
                </>
              ) : (
                /* ✅ SHOW Auth buttons when NOT authenticated */
                <AuthButtons />
              )}
            </div>

            {/* Mobile Menu Button - Only show when authenticated */}
            {isAuthenticated && (
              <button
                onClick={() => setIsMenuOpen(!isMenuOpen)}
                style={{
                  display: 'none',
                  background: 'none',
                  border: 'none',
                  cursor: 'pointer',
                  padding: '0.5rem'
                }}
              >
                <div style={{
                  width: '24px',
                  height: '2px',
                  backgroundColor: '#333',
                  margin: '4px 0',
                  transition: '0.3s'
                }} />
                <div style={{
                  width: '24px',
                  height: '2px',
                  backgroundColor: '#333',
                  margin: '4px 0',
                  transition: '0.3s'
                }} />
                <div style={{
                  width: '24px',
                  height: '2px',
                  backgroundColor: '#333',
                  margin: '4px 0',
                  transition: '0.3s'
                }} />
              </button>
            )}
          </div>
        </div>
      </nav>

      {/* Mobile Menu - Only for authenticated users */}
      {isAuthenticated && isMenuOpen && (
        <div style={{
          position: 'fixed',
          top: '64px',
          left: 0,
          right: 0,
          backgroundColor: 'white',
          zIndex: 999,
          boxShadow: '0 5px 15px rgba(0,0,0,0.1)',
          padding: '1rem',
          display: 'none' // Hide on desktop
        }}>
          {navItems.map((item) => (
            <button
              key={item.id}
              onClick={() => {
                handleNavClick(item.id);
                setIsMenuOpen(false);
              }}
              style={{
                width: '100%',
                padding: '1rem',
                textAlign: 'left',
                background: 'none',
                border: 'none',
                borderBottom: '1px solid #eee',
                display: 'flex',
                alignItems: 'center',
                gap: '0.75rem',
                cursor: 'pointer',
                fontSize: '1rem',
                color: activeSection === item.id ? '#1976d2' : '#333'
              }}
            >
              <span>{item.icon}</span>
              {item.label}
            </button>
          ))}
        </div>
      )}

      <style>
        {`
          @keyframes fadeInDown {
            from {
              opacity: 0;
              transform: translateY(-10px);
            }
            to {
              opacity: 1;
              transform: translateY(0);
            }
          }
          
          @media (max-width: 768px) {
            /* Show mobile menu button on small screens */
            button[style*="display: none"] {
              display: block !important;
            }
            
            /* Hide desktop nav items on small screens */
            div[style*="display: flex"] {
              display: none !important;
            }
            
            /* Show mobile menu when open */
            div[style*="display: none"][style*="position: fixed"] {
              display: block !important;
            }
          }
        `}
      </style>
    </>
  );
};

export default Navbar;