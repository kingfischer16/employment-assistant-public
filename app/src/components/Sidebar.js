import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Sidebar.css';

const Sidebar = () => {
  const location = useLocation();
  const { user, logout } = useAuth();

  const handleLogout = () => {
    if (window.confirm('Are you sure you want to logout?')) {
      logout();
    }
  };

  const menuItems = [
    { path: '/experience', label: 'Experience', icon: '👤' },
    { path: '/preferences', label: 'Preferences', icon: '⚙️' },
    { path: '/applications', label: 'Applications', icon: '📄' },
    { path: '/settings', label: 'Settings', icon: '🔧' }
  ];

  return (
    <nav className="sidebar">
      <div className="sidebar-header">
        <h2>Applyza</h2>
        <p>Smart Job Applications</p>
      </div>
      
      <ul className="sidebar-menu">
        {menuItems.map((item) => (
          <li key={item.path}>
            <Link 
              to={item.path}
              className={`sidebar-link ${location.pathname === item.path ? 'active' : ''}`}
            >
              <span className="sidebar-icon">{item.icon}</span>
              {item.label}
            </Link>
          </li>
        ))}
      </ul>
      
      <div className="sidebar-footer">
        <div className="sidebar-user">
          <span className="user-name">{user?.full_name || user?.email}</span>
        </div>
        <Link to="/about" className="sidebar-link">
          <span className="sidebar-icon">ℹ️</span>
          About
        </Link>
        <button onClick={handleLogout} className="sidebar-link logout-btn">
          <span className="sidebar-icon">🚪</span>
          Logout
        </button>
      </div>
    </nav>
  );
};

export default Sidebar;