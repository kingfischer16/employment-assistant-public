import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import './EmploymentHistory.css';

const EmploymentHistory = () => {
  const { apiCall } = useAuth();
  const [employmentList, setEmploymentList] = useState([]);
  const [editingId, setEditingId] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [formData, setFormData] = useState({
    title: '',
    company: '',
    startDate: '',
    endDate: '',
    description: '',
    isCurrentPosition: false
  });

  // Using auth context for API calls

  // Load employment history on component mount
  useEffect(() => {
    loadEmploymentHistory();
  }, []);

  const loadEmploymentHistory = async () => {
    try {
      setIsLoading(true);
      const data = await apiCall('/api/employment-history/');
      const employment = data
        .sort((a, b) => new Date(b.start_date || 0) - new Date(a.start_date || 0));
      setEmploymentList(employment);
    } catch (err) {
      setError(`Failed to load employment history: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      title: '',
      company: '',
      startDate: '',
      endDate: '',
      description: '',
      isCurrentPosition: false
    });
  };

  const startEdit = (employment = null) => {
    if (employment) {
      setEditingId(employment.id);
      setFormData({
        title: employment.job_title || '',
        company: employment.company || '',
        startDate: employment.start_date ? employment.start_date.slice(0, 7) : '', // Convert YYYY-MM-DD to YYYY-MM
        endDate: employment.end_date ? employment.end_date.slice(0, 7) : '',
        description: employment.responsibilities || '',
        isCurrentPosition: !employment.end_date
      });
    } else {
      setEditingId('new');
      resetForm();
    }
  };

  const cancelEdit = () => {
    setEditingId(null);
    resetForm();
  };

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleCurrentPositionChange = (isChecked) => {
    setFormData(prev => ({
      ...prev,
      isCurrentPosition: isChecked,
      endDate: isChecked ? '' : prev.endDate
    }));
  };

  const validateForm = () => {
    const errors = [];
    
    if (!formData.title.trim()) errors.push('Position title is required');
    if (!formData.company.trim()) errors.push('Company name is required');
    if (!formData.startDate) errors.push('Start date is required');
    if (!formData.description.trim()) errors.push('Job description is required');
    
    if (formData.title.length > 100) errors.push('Position title cannot exceed 100 characters');
    if (formData.company.length > 100) errors.push('Company name cannot exceed 100 characters');
    if (formData.description.length > 2000) errors.push('Description cannot exceed 2000 characters');
    
    const startDate = new Date(formData.startDate);
    if (startDate > new Date()) errors.push('Start date cannot be in the future');
    
    if (!formData.isCurrentPosition && formData.endDate) {
      const endDate = new Date(formData.endDate);
      if (endDate > new Date()) errors.push('End date cannot be in the future');
      if (endDate < startDate) errors.push('End date cannot be before start date');
    }
    
    return errors;
  };

  const saveEmployment = async () => {
    const validationErrors = validateForm();
    if (validationErrors.length > 0) {
      setError(validationErrors.join(', '));
      return;
    }

    try {
      setIsLoading(true);
      setError(null);

      const employmentData = {
        job_title: formData.title.trim(),
        company: formData.company.trim(),
        responsibilities: formData.description.trim(),
        start_date: formData.startDate + '-01', // Convert YYYY-MM to YYYY-MM-01
        end_date: formData.isCurrentPosition ? null : (formData.endDate ? formData.endDate + '-01' : null),
        employment_type: 'full-time'
      };

      if (editingId === 'new') {
        await apiCall('/api/employment-history/', {
          method: 'POST',
          body: JSON.stringify(employmentData)
        });
      } else {
        await apiCall(`/api/employment-history/${editingId}`, {
          method: 'PUT',
          body: JSON.stringify(employmentData)
        });
      }

      await loadEmploymentHistory();
      setEditingId(null);
      resetForm();
    } catch (err) {
      setError(`Failed to save employment: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const deleteEmployment = async (id) => {
    if (!window.confirm('Are you sure you want to delete this employment entry?')) {
      return;
    }

    try {
      setIsLoading(true);
      await apiCall(`/api/employment-history/${id}`, { method: 'DELETE' });
      await loadEmploymentHistory();
    } catch (err) {
      setError(`Failed to delete employment: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'Present';
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long'
    });
  };

  if (isLoading && employmentList.length === 0) {
    return <div className="loading">Loading employment history...</div>;
  }

  return (
    <div className="employment-history">
      <div className="employment-header">
        <h3>Employment History</h3>
        <button 
          className="btn-primary"
          onClick={() => startEdit()}
          disabled={editingId !== null}
        >
          Add Employment
        </button>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {editingId && (
        <div className="employment-form">
          <h4>{editingId === 'new' ? 'Add New Position' : 'Edit Position'}</h4>
          
          <div className="form-group">
            <label>Position Title *</label>
            <input
              type="text"
              value={formData.title}
              onChange={(e) => handleInputChange('title', e.target.value)}
              maxLength={100}
              placeholder="e.g. Senior Software Engineer"
            />
            <small>{formData.title.length}/100 characters</small>
          </div>

          <div className="form-group">
            <label>Company Name *</label>
            <input
              type="text"
              value={formData.company}
              onChange={(e) => handleInputChange('company', e.target.value)}
              maxLength={100}
              placeholder="e.g. Tech Corp Inc."
            />
            <small>{formData.company.length}/100 characters</small>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Start Date *</label>
              <input
                type="month"
                value={formData.startDate}
                onChange={(e) => handleInputChange('startDate', e.target.value)}
                max={new Date().toISOString().slice(0, 7)}
              />
            </div>

            <div className="form-group">
              <label>End Date</label>
              <input
                type="month"
                value={formData.endDate}
                onChange={(e) => handleInputChange('endDate', e.target.value)}
                max={new Date().toISOString().slice(0, 7)}
                disabled={formData.isCurrentPosition}
              />
            </div>
          </div>

          <div className="form-group">
            <label className="checkbox-label">
              <input
                type="checkbox"
                checked={formData.isCurrentPosition}
                onChange={(e) => handleCurrentPositionChange(e.target.checked)}
              />
              I currently work here
            </label>
          </div>

          <div className="form-group">
            <label>Job Description *</label>
            <textarea
              value={formData.description}
              onChange={(e) => handleInputChange('description', e.target.value)}
              maxLength={2000}
              rows={6}
              placeholder="Describe your role, responsibilities, accomplishments, and key achievements..."
            />
            <small>{formData.description.length}/2000 characters</small>
          </div>

          <div className="form-actions">
            <button 
              className="btn-secondary"
              onClick={cancelEdit}
              disabled={isLoading}
            >
              Cancel
            </button>
            <button 
              className="btn-primary"
              onClick={saveEmployment}
              disabled={isLoading}
            >
              {isLoading ? 'Saving...' : 'Save'}
            </button>
          </div>
        </div>
      )}

      <div className="employment-list">
        {employmentList.length === 0 ? (
          <div className="empty-state">
            <p>No employment history added yet.</p>
            <p>Click "Add Employment" to get started.</p>
          </div>
        ) : (
          employmentList.map((employment) => (
            <div key={employment.id} className="employment-card">
              <div className="employment-header-card">
                <div className="employment-info">
                  <h4>{employment.job_title}</h4>
                  <p className="company">{employment.company}</p>
                  <p className="dates">
                    {formatDate(employment.start_date)} - {formatDate(employment.end_date)}
                  </p>
                </div>
                <div className="employment-actions">
                  <button 
                    className="btn-secondary"
                    onClick={() => startEdit(employment)}
                    disabled={editingId !== null}
                  >
                    Edit
                  </button>
                  <button 
                    className="btn-danger"
                    onClick={() => deleteEmployment(employment.id)}
                    disabled={isLoading}
                  >
                    Delete
                  </button>
                </div>
              </div>
              {employment.responsibilities && (
                <div className="employment-description">
                  <p>{employment.responsibilities}</p>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default EmploymentHistory;