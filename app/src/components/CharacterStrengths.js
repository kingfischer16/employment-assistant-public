import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import './CharacterStrengths.css';

const CharacterStrengths = () => {
  const { apiCall } = useAuth();
  const [strengthsList, setStrengthsList] = useState([]);
  const [editingId, setEditingId] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [formData, setFormData] = useState({
    strength_name: '',
    description: '',
    self_rating: 3
  });

  // Predefined strength suggestions
  const predefinedStrengths = [
    'Problem Solving', 'Leadership', 'Communication', 'Teamwork', 'Creativity',
    'Strategic Thinking', 'Time Management', 'Adaptability', 'Critical Thinking',
    'Project Management', 'Mentoring', 'Analytical Skills', 'Decision Making',
    'Conflict Resolution', 'Innovation', 'Customer Focus', 'Attention to Detail'
  ];

  useEffect(() => {
    loadStrengths();
  }, []);

  const loadStrengths = async () => {
    try {
      setIsLoading(true);
      const data = await apiCall('/api/character-strengths/');
      const strengths = data
        .sort((a, b) => (a.strength_name || '').localeCompare(b.strength_name || ''));
      setStrengthsList(strengths);
    } catch (err) {
      setError(`Failed to load character strengths: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      strength_name: '',
      description: '',
      self_rating: 3
    });
  };

  const startEdit = (strength = null) => {
    if (strength) {
      setEditingId(strength.id);
      setFormData({
        strength_name: strength.strength_name || '',
        description: strength.description || '',
        self_rating: strength.self_rating || 3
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

  const handlePredefinedStrength = (strengthName) => {
    setFormData(prev => ({
      ...prev,
      strength_name: strengthName
    }));
  };

  const validateForm = () => {
    const errors = [];
    
    if (!formData.strength_name.trim()) errors.push('Strength name is required');
    if (formData.strength_name.length > 100) errors.push('Strength name cannot exceed 100 characters');
    if (formData.description.length > 200) errors.push('Description cannot exceed 200 characters');
    if (formData.self_rating < 1 || formData.self_rating > 5) errors.push('Self rating must be between 1 and 5');
    
    return errors;
  };

  const saveStrength = async () => {
    const validationErrors = validateForm();
    if (validationErrors.length > 0) {
      setError(validationErrors.join(', '));
      return;
    }

    try {
      setIsLoading(true);
      setError(null);

      const strengthData = {
        strength_name: formData.strength_name.trim(),
        description: formData.description.trim() || null,
        self_rating: parseInt(formData.self_rating)
      };

      if (editingId === 'new') {
        await apiCall('/api/character-strengths/', {
          method: 'POST',
          body: JSON.stringify(strengthData)
        });
      } else {
        await apiCall(`/api/character-strengths/${editingId}`, {
          method: 'PUT',
          body: JSON.stringify(strengthData)
        });
      }

      await loadStrengths();
      setEditingId(null);
      resetForm();
    } catch (err) {
      setError(`Failed to save character strength: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const deleteStrength = async (id) => {
    if (!window.confirm('Are you sure you want to delete this character strength?')) {
      return;
    }

    try {
      setIsLoading(true);
      await apiCall(`/api/character-strengths/${id}`, { method: 'DELETE' });
      await loadStrengths();
    } catch (err) {
      setError(`Failed to delete character strength: ${err.message}`);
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
          onClick={interactive ? () => handleInputChange('self_rating', i) : undefined}
        >
          ★
        </span>
      );
    }
    return <div className="star-rating">{stars}</div>;
  };

  const getRatingText = (rating) => {
    const ratingTexts = {
      1: 'Developing',
      2: 'Basic',
      3: 'Proficient',
      4: 'Advanced',
      5: 'Expert'
    };
    return ratingTexts[rating] || 'Unrated';
  };

  if (isLoading && strengthsList.length === 0) {
    return <div className="loading">Loading character strengths...</div>;
  }

  return (
    <div className="character-strengths">
      <div className="strengths-header">
        <h3>Character Strengths</h3>
        <button 
          className="btn-primary"
          onClick={() => startEdit()}
          disabled={editingId !== null}
        >
          Add Strength
        </button>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {editingId && (
        <div className="strengths-form">
          <h4>{editingId === 'new' ? 'Add New Strength' : 'Edit Strength'}</h4>
          
          <div className="form-group">
            <label>Strength Name *</label>
            <input
              type="text"
              value={formData.strength_name}
              onChange={(e) => handleInputChange('strength_name', e.target.value)}
              maxLength={100}
              placeholder="e.g. Problem Solving"
            />
            <small>{formData.strength_name.length}/100 characters</small>
            
            <div className="predefined-strengths">
              <p>Quick select:</p>
              <div className="strength-tags">
                {predefinedStrengths.map((strength) => (
                  <button
                    key={strength}
                    type="button"
                    className="strength-tag"
                    onClick={() => handlePredefinedStrength(strength)}
                  >
                    {strength}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="form-group">
            <label>Self Rating *</label>
            <div className="rating-section">
              {renderStarRating(formData.self_rating, true)}
              <span className="rating-text">{getRatingText(formData.self_rating)}</span>
            </div>
            <small>Rate your proficiency from 1 (Developing) to 5 (Expert)</small>
          </div>

          <div className="form-group">
            <label>Description</label>
            <textarea
              value={formData.description}
              onChange={(e) => handleInputChange('description', e.target.value)}
              maxLength={200}
              rows={3}
              placeholder="Brief description of this strength..."
            />
            <small>{formData.description.length}/200 characters</small>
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
              onClick={saveStrength}
              disabled={isLoading}
            >
              {isLoading ? 'Saving...' : 'Save'}
            </button>
          </div>
        </div>
      )}

      <div className="strengths-list">
        {strengthsList.length === 0 ? (
          <div className="empty-state">
            <p>No character strengths added yet.</p>
            <p>Click "Add Strength" to get started.</p>
          </div>
        ) : (
          <div className="strengths-grid">
            {strengthsList.map((strength) => (
              <div key={strength.id} className="strength-card">
                <div className="strength-header">
                  <h4>{strength.strength_name}</h4>
                  <div className="strength-actions">
                    <button 
                      className="btn-secondary btn-small"
                      onClick={() => startEdit(strength)}
                      disabled={editingId !== null}
                    >
                      Edit
                    </button>
                    <button 
                      className="btn-danger btn-small"
                      onClick={() => deleteStrength(strength.id)}
                      disabled={isLoading}
                    >
                      Delete
                    </button>
                  </div>
                </div>
                
                <div className="strength-rating">
                  {renderStarRating(strength.self_rating)}
                  <span className="rating-label">{getRatingText(strength.self_rating)}</span>
                </div>

                {strength.description && (
                  <div className="strength-description">
                    <p>{strength.description}</p>
                  </div>
                )}

              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default CharacterStrengths;