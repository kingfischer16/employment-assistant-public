import React, { useState } from 'react';
import EmploymentHistory from '../components/EmploymentHistory';
import SkillsManagement from '../components/SkillsManagement';
import CertificationsManagement from '../components/CertificationsManagement';
import CharacterStrengths from '../components/CharacterStrengths';
import './Pages.css';

const Experience = () => {
  const [activeTab, setActiveTab] = useState('employment');

  const tabs = [
    { id: 'employment', label: 'Employment', icon: '💼' },
    { id: 'skills', label: 'Skills', icon: '🛠️' },
    { id: 'certifications', label: 'Certifications', icon: '🏆' },
    { id: 'character', label: 'Character Strengths', icon: '💪' }
  ];

  const renderTabContent = () => {
    switch (activeTab) {
      case 'employment':
        return (
          <div className="tab-content">
            <EmploymentHistory />
          </div>
        );
      case 'skills':
        return (
          <div className="tab-content">
            <SkillsManagement />
          </div>
        );
      case 'certifications':
        return (
          <div className="tab-content">
            <CertificationsManagement />
          </div>
        );
      case 'character':
        return (
          <div className="tab-content">
            <CharacterStrengths />
          </div>
        );
      default:
        return null;
    }
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>Experience</h1>
        <p>Manage your professional background and skills</p>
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

export default Experience;