import React, { useState } from 'react';
import './Pages.css';

const Settings = () => {
  const [userTokens] = useState(25); // Mock data

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>Settings</h1>
        <p>Manage your account and preferences</p>
      </div>

      <div className="settings-sections">
        <div className="settings-section">
          <h3>Account Information</h3>
          <div className="settings-item">
            <label>Email</label>
            <input type="email" defaultValue="user@example.com" />
          </div>
          <div className="settings-item">
            <label>Name</label>
            <input type="text" defaultValue="John Doe" />
          </div>
          <button className="btn-primary">Update Profile</button>
        </div>

        <div className="settings-section">
          <h3>Token Balance</h3>
          <div className="token-info">
            <div className="token-balance">
              <span className="token-count">{userTokens}</span>
              <span className="token-label">tokens remaining</span>
            </div>
            <p>Each generation (evaluation, CV, cover letter) costs 1 token</p>
            <button className="btn-primary">Purchase Tokens</button>
          </div>
        </div>

        <div className="settings-section">
          <h3>Preferences</h3>
          <div className="settings-item">
            <label>
              <input type="checkbox" defaultChecked />
              Email notifications for completed generations
            </label>
          </div>
          <div className="settings-item">
            <label>
              <input type="checkbox" />
              Marketing emails
            </label>
          </div>
          <button className="btn-primary">Save Preferences</button>
        </div>

        <div className="settings-section danger-zone">
          <h3>Danger Zone</h3>
          <button className="btn-danger">Delete Account</button>
        </div>
      </div>
    </div>
  );
};

export default Settings;