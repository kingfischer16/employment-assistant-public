import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import './ValuesManagement.css';

const ValuesManagement = () => {
  const { apiCall } = useAuth();
  const [valuesList, setValuesList] = useState([]);
  const [editingId, setEditingId] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [formData, setFormData] = useState({
    value_name: '',
    importance_rating: 3
  });

  // Predefined work values
  const predefinedValues = [
    'Work-Life Balance', 'Autonomy', 'Recognition', 'Creativity', 'Innovation',
    'Job Security', 'Career Advancement', 'Learning Opportunities', 'Competitive Salary',
    'Team Collaboration', 'Flexibility', 'Purpose & Meaning', 'Leadership Opportunities',
    'Intellectual Challenge', 'Company Culture', 'Remote Work', 'Travel Opportunities',
    'Social Impact', 'Mentorship', 'Diversity & Inclusion'
  ];

  useEffect(() => {
    loadValues();
  }, []);

  const loadValues = async () => {
    try {
      setIsLoading(true);
      const data = await apiCall('/api/values/');
      const values = data
        .sort((a, b) => (b.importance_rating || 0) - (a.importance_rating || 0));
      setValuesList(values);
    } catch (err) {
      setError(`Failed to load values: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      value_name: '',
      importance_rating: 3
    });
  };

  const startEdit = (value = null) => {
    if (value) {
      setEditingId(value.id);
      setFormData({
        value_name: value.value_name || '',
        importance_rating: value.importance_rating || 3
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

  const handlePredefinedValue = (valueName) => {
    setFormData(prev => ({
      ...prev,
      value_name: valueName
    }));
  };

  const validateForm = () => {
    const errors = [];
    
    if (!formData.value_name.trim()) errors.push('Value name is required');
    if (formData.value_name.length > 100) errors.push('Value name cannot exceed 100 characters');
    if (formData.importance_rating < 1 || formData.importance_rating > 5) errors.push('Importance rating must be between 1 and 5');
    
    return errors;
  };

  const saveValue = async () => {
    const validationErrors = validateForm();
    if (validationErrors.length > 0) {
      setError(validationErrors.join(', '));
      return;
    }

    try {
      setIsLoading(true);
      setError(null);

      const valueData = {
        value_name: formData.value_name.trim(),
        importance_rating: parseInt(formData.importance_rating),
        description: null
      };

      if (editingId === 'new') {
        await apiCall('/api/values/', {
          method: 'POST',
          body: JSON.stringify(valueData)
        });
      } else {
        await apiCall(`/api/values/${editingId}`, {
          method: 'PUT',
          body: JSON.stringify(valueData)
        });
      }

      await loadValues();
      setEditingId(null);
      resetForm();
    } catch (err) {
      setError(`Failed to save value: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const deleteValue = async (id) => {
    if (!window.confirm('Are you sure you want to delete this value?')) {
      return;
    }

    try {
      setIsLoading(true);
      await apiCall(`/api/values/${id}`, { method: 'DELETE' });
      await loadValues();
    } catch (err) {
      setError(`Failed to delete value: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const renderStarRating = (rating, interactive = false) => {
    const stars = [];
    for (let i = 1; i <= 5; i++) {
      stars.push(
        <span
          key={i}
          className={`star ${i <= rating ? 'filled' : 'empty'} ${interactive ? 'interactive' : ''}`}
          onClick={interactive ? () => handleInputChange('importance_rating', i) : undefined}
        >
          ★
        </span>
      );
    }
    return <div className="star-rating">{stars}</div>;
  };

  const getRatingText = (rating) => {
    const ratingTexts = {
      1: 'Not Important',
      2: 'Somewhat Important',
      3: 'Moderately Important',
      4: 'Very Important',
      5: 'Extremely Important'
    };
    return ratingTexts[rating] || 'Unrated';
  };

  const getRatingColor = (rating) => {
    const colors = {
      1: '#6c757d',
      2: '#ffc107',
      3: '#fd7e14',
      4: '#dc3545',
      5: '#28a745'
    };
    return colors[rating] || '#6c757d';
  };

  if (isLoading && valuesList.length === 0) {
    return <div className="loading">Loading values...</div>;
  }

  return (
    <div className="values-management">
      <div className="values-header">
        <h3>Work Values</h3>
        <button 
          className="btn-primary"
          onClick={() => startEdit()}
          disabled={editingId !== null}
        >
          Add Value
        </button>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {editingId && (
        <div className="values-form">
          <h4>{editingId === 'new' ? 'Add New Value' : 'Edit Value'}</h4>
          
          <div className="form-group">
            <label>Value Name *</label>
            <input
              type="text"
              value={formData.value_name}
              onChange={(e) => handleInputChange('value_name', e.target.value)}
              maxLength={100}
              placeholder="e.g. Work-Life Balance"
            />
            <small>{formData.value_name.length}/100 characters</small>
            
            <div className="predefined-values">
              <p>Quick select:</p>
              <div className="value-tags">
                {predefinedValues.map((value) => (
                  <button
                    key={value}
                    type="button"
                    className="value-tag"
                    onClick={() => handlePredefinedValue(value)}
                  >
                    {value}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="form-group">
            <label>Importance Rating *</label>
            <div className="rating-section">
              {renderStarRating(formData.importance_rating, true)}
              <span className="rating-text">{getRatingText(formData.importance_rating)}</span>
            </div>
            <small>Rate the importance from 1 (Not Important) to 5 (Extremely Important)</small>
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
              onClick={saveValue}
              disabled={isLoading}
            >
              {isLoading ? 'Saving...' : 'Save'}
            </button>
          </div>
        </div>
      )}

      <div className="values-list">
        {valuesList.length === 0 ? (
          <div className="empty-state">
            <p>No work values added yet.</p>
            <p>Click "Add Value" to define what's important to you in your career.</p>
          </div>
        ) : (
          <>
            <div className="values-summary">
              <p>{valuesList.length} value{valuesList.length !== 1 ? 's' : ''} defined</p>
            </div>
            <div className="values-grid">
              {valuesList.map((value) => (
                <div key={value.id} className="value-card">
                  <div className="value-header">
                    <h4>{value.value_name}</h4>
                    <div className="value-actions">
                      <button 
                        className="btn-secondary btn-small"
                        onClick={() => startEdit(value)}
                        disabled={editingId !== null}
                      >
                        Edit
                      </button>
                      <button 
                        className="btn-danger btn-small"
                        onClick={() => deleteValue(value.id)}
                        disabled={isLoading}
                      >
                        Delete
                      </button>
                    </div>
                  </div>
                  
                  <div className="value-rating">
                    {renderStarRating(value.importance_rating)}
                    <span 
                      className="rating-label"
                      style={{ color: getRatingColor(value.importance_rating) }}
                    >
                      {getRatingText(value.importance_rating)}
                    </span>
                  </div>


                  <div className="value-priority-indicator">
                    <div 
                      className="priority-bar"
                      style={{
                        width: `${(value.importance_rating / 5) * 100}%`,
                        backgroundColor: getRatingColor(value.importance_rating)
                      }}
                    ></div>
                  </div>
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export default ValuesManagement;