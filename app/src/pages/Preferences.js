import React, { useState } from 'react';
import ValuesManagement from '../components/ValuesManagement';
import CulturePreferences from '../components/CulturePreferences';
import CareerGoals from '../components/CareerGoals';
import './Pages.css';

const Preferences = () => {
  const [activeTab, setActiveTab] = useState('values');

  const tabs = [
    { id: 'values', label: 'Values', icon: '⭐' },
    { id: 'culture', label: 'Culture', icon: '🏢' },
    { id: 'goals', label: 'Goals', icon: '🎯' }
  ];

  const renderTabContent = () => {
    switch (activeTab) {
      case 'values':
        return (
          <div className="tab-content">
            <ValuesManagement />
          </div>
        );
      case 'culture':
        return (
          <div className="tab-content">
            <CulturePreferences />
          </div>
        );
      case 'goals':
        return (
          <div className="tab-content">
            <CareerGoals />
          </div>
        );
      default:
        return null;
    }
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>Preferences</h1>
        <p>Define your career preferences and requirements</p>
      </div>

      <div className="tabs-container">
        <div className="tabs-nav">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              className={`tab-btn ${activeTab === tab.id ? 'active' : ''}`}
              onClick={() => setActiveTab(tab.id)}
            >
              <span className="tab-icon">{tab.icon}</span>
              {tab.label}
            </button>
          ))}
        </div>

        {renderTabContent()}
      </div>
    </div>
  );
};

export default Preferences;