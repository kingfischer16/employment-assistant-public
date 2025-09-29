import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Pages.css';

const Applications = () => {
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const { token } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    fetchApplications();
  }, []);

  const fetchApplications = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/applications/', {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        setApplications(data);
      } else {
        setError('Failed to load applications');
      }
    } catch (err) {
      setError('Failed to connect to server');
    } finally {
      setLoading(false);
    }
  };

  const handleNewApplication = () => {
    navigate('/applications/new');
  };

  const handleViewApplication = (appId) => {
    navigate(`/applications/${appId}`);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString();
  };

  if (loading) {
    return (
      <div className="page-container">
        <div className="loading">Loading applications...</div>
      </div>
    );
  }

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>Applications</h1>
        <p>Manage your job applications and generate tailored content</p>
        <button className="btn-primary" onClick={handleNewApplication}>New Application</button>
      </div>

      {error && <div className="error-message">{error}</div>}

      <div className="applications-list">
        {applications.length === 0 ? (
          <div className="empty-state">
            <h3>No applications yet</h3>
            <p>Create your first job application to get started with AI-powered evaluation and content generation.</p>
            <button className="btn-primary" onClick={handleNewApplication}>Create First Application</button>
          </div>
        ) : (
          <div className="applications-grid">
            {applications.map((app) => (
              <div 
                key={app.id} 
                className="application-card clickable-card" 
                onClick={() => handleViewApplication(app.id)}
              >
                <h3>{app.title}</h3>
                <p className="company">{app.company}</p>
                <p className="date">Created: {formatDate(app.created_at)}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default Applications;