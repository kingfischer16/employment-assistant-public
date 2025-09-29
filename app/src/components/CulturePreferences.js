import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import './CulturePreferences.css';

const CulturePreferences = () => {
  const { apiCall } = useAuth();
  const [preferencesList, setPreferencesList] = useState([]);
  const [editingId, setEditingId] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [formData, setFormData] = useState({
    preference_type: '',
    importance_level: 'preferred'
  });

  // Predefined culture preference types
  const predefinedTypes = [
    'Team Collaboration', 'Work Environment', 'Communication Style', 'Leadership Style',
    'Decision Making', 'Innovation Culture', 'Learning & Development', 'Work-Life Integration',
    'Diversity & Inclusion', 'Performance Culture', 'Company Values', 'Social Activities',
    'Remote Work Culture', 'Meeting Culture', 'Feedback Culture', 'Risk Taking',
    'Hierarchy Level', 'Company Size', 'Industry Focus', 'Growth Stage'
  ];

  // Importance levels
  const importanceLevels = [
    { value: 'must-have', label: 'Must Have', color: '#dc3545' },
    { value: 'preferred', label: 'Preferred', color: '#ffc107' },
    { value: 'nice-to-have', label: 'Nice to Have', color: '#28a745' }
  ];

  useEffect(() => {
    loadPreferences();
  }, []);

  const loadPreferences = async () => {
    try {
      setIsLoading(true);
      const data = await apiCall('/api/culture-preferences/');
      const preferences = data
        .sort((a, b) => {
          const importanceOrder = { 'must-have': 3, 'preferred': 2, 'nice-to-have': 1 };
          return (importanceOrder[b.importance_level] || 0) - (importanceOrder[a.importance_level] || 0);
        });
      setPreferencesList(preferences);
    } catch (err) {
      setError(`Failed to load culture preferences: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      preference_type: '',
      importance_level: 'preferred'
    });
  };

  const startEdit = (preference = null) => {
    if (preference) {
      setEditingId(preference.id);
      setFormData({
        preference_type: preference.preference_type || '',
        importance_level: preference.importance_level || 'preferred'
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

  const handlePredefinedType = (type) => {
    setFormData(prev => ({
      ...prev,
      preference_type: type
    }));
  };

  const validateForm = () => {
    const errors = [];
    
    if (!formData.preference_type.trim()) errors.push('Preference type is required');
    
    return errors;
  };

  const savePreference = async () => {
    const validationErrors = validateForm();
    if (validationErrors.length > 0) {
      setError(validationErrors.join(', '));
      return;
    }

    try {
      setIsLoading(true);
      setError(null);

      const preferenceData = {
        preference_type: formData.preference_type.trim(),
        description: null,
        importance_level: formData.importance_level
      };

      if (editingId === 'new') {
        await apiCall('/api/culture-preferences/', {
          method: 'POST',
          body: JSON.stringify(preferenceData)
        });
      } else {
        await apiCall(`/api/culture-preferences/${editingId}`, {
          method: 'PUT',
          body: JSON.stringify(preferenceData)
        });
      }

      await loadPreferences();
      setEditingId(null);
      resetForm();
    } catch (err) {
      setError(`Failed to save culture preference: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const deletePreference = async (id) => {
    if (!window.confirm('Are you sure you want to delete this culture preference?')) {
      return;
    }

    try {
      setIsLoading(true);
      await apiCall(`/api/culture-preferences/${id}`, { method: 'DELETE' });
      await loadPreferences();
    } catch (err) {
      setError(`Failed to delete culture preference: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const getImportanceConfig = (level) => {
    return importanceLevels.find(l => l.value === level) || importanceLevels[1];
  };

  if (isLoading && preferencesList.length === 0) {
    return <div className="loading">Loading culture preferences...</div>;
  }

  return (
    <div className="culture-preferences">
      <div className="preferences-header">
        <h3>Workplace Culture</h3>
        <button 
          className="btn-primary"
          onClick={() => startEdit()}
          disabled={editingId !== null}
        >
          Add Preference
        </button>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {editingId && (
        <div className="preferences-form">
          <h4>{editingId === 'new' ? 'Add New Culture Preference' : 'Edit Culture Preference'}</h4>
          
          <div className="form-group">
            <label>Preference Type *</label>
            <input
              type="text"
              value={formData.preference_type}
              onChange={(e) => handleInputChange('preference_type', e.target.value)}
              placeholder="e.g. Team Collaboration"
            />
            
            <div className="predefined-types">
              <p>Quick select:</p>
              <div className="type-tags">
                {predefinedTypes.map((type) => (
                  <button
                    key={type}
                    type="button"
                    className="type-tag"
                    onClick={() => handlePredefinedType(type)}
                  >
                    {type}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="form-group">
            <label>Importance Level *</label>
            <div className="importance-selector">
              {importanceLevels.map((level) => (
                <label key={level.value} className="importance-option">
                  <input
                    type="radio"
                    name="importance_level"
                    value={level.value}
                    checked={formData.importance_level === level.value}
                    onChange={(e) => handleInputChange('importance_level', e.target.value)}
                  />
                  <span 
                    className="importance-label"
                    style={{ borderColor: level.color }}
                  >
                    {level.label}
                  </span>
                </label>
              ))}
            </div>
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
              onClick={savePreference}
              disabled={isLoading}
            >
              {isLoading ? 'Saving...' : 'Save'}
            </button>
          </div>
        </div>
      )}

      <div className="preferences-list">
        {preferencesList.length === 0 ? (
          <div className="empty-state">
            <p>No culture preferences added yet.</p>
            <p>Click "Add Preference" to define your ideal workplace culture.</p>
          </div>
        ) : (
          <>
            <div className="preferences-summary">
              <p>{preferencesList.length} culture preference{preferencesList.length !== 1 ? 's' : ''} defined</p>
            </div>
            <div className="preferences-grid">
              {preferencesList.map((preference) => {
                const importanceConfig = getImportanceConfig(preference.importance_level);
                return (
                  <div key={preference.id} className="preference-card">
                    <div className="preference-header">
                      <div className="preference-title-section">
                        <h4>{preference.preference_type}</h4>
                        <span 
                          className="importance-badge"
                          style={{ 
                            backgroundColor: importanceConfig.color,
                            color: preference.importance_level === 'nice-to-have' ? 'white' : '#1a1a1a'
                          }}
                        >
                          {importanceConfig.label}
                        </span>
                      </div>
                      <div className="preference-actions">
                        <button 
                          className="btn-secondary btn-small"
                          onClick={() => startEdit(preference)}
                          disabled={editingId !== null}
                        >
                          Edit
                        </button>
                        <button 
                          className="btn-danger btn-small"
                          onClick={() => deletePreference(preference.id)}
                          disabled={isLoading}
                        >
                          Delete
                        </button>
                      </div>
                    </div>


                    <div 
                      className="preference-priority-line"
                      style={{ backgroundColor: importanceConfig.color }}
                    ></div>
                  </div>
                );
              })}
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export default CulturePreferences;