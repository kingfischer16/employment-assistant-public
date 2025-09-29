import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import './CareerGoals.css';

const CareerGoals = () => {
  const { apiCall } = useAuth();
  const [goalsList, setGoalsList] = useState([]);
  const [editingId, setEditingId] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('short-term');
  const [formData, setFormData] = useState({
    goal_type: 'short-term',
    title: '',
    timeline: '',
    category: ''
  });

  // Goal categories
  const goalCategories = [
    'Role Advancement', 'Skill Development', 'Industry Change', 'Leadership',
    'Salary Increase', 'Location Change', 'Company Size', 'Work-Life Balance',
    'Entrepreneurship', 'Education', 'Network Building', 'Recognition'
  ];

  // Timeline options
  const timelineOptions = {
    'short-term': ['3 months', '6 months', '1 year', '1-2 years'],
    'long-term': ['2-3 years', '3-5 years', '5+ years']
  };

  useEffect(() => {
    loadGoals();
  }, []);

  const loadGoals = async () => {
    try {
      setIsLoading(true);
      const data = await apiCall('/api/career-goals/');
      const goals = data
        .sort((a, b) => (a.title || '').localeCompare(b.title || ''));
      setGoalsList(goals);
    } catch (err) {
      setError(`Failed to load career goals: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      goal_type: activeTab,
      title: '',
      timeline: '',
      category: ''
    });
  };

  const startEdit = (goal = null) => {
    if (goal) {
      setEditingId(goal.id);
      setFormData({
        goal_type: goal.goal_type || 'short-term',
        title: goal.title || '',
        timeline: goal.timeline || '',
        category: goal.category || ''
      });
      setActiveTab(goal.goal_type || 'short-term');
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

  const handleTabChange = (tab) => {
    setActiveTab(tab);
    if (editingId === 'new') {
      setFormData(prev => ({
        ...prev,
        goal_type: tab,
        timeline: ''
      }));
    }
  };

  const validateForm = () => {
    const errors = [];
    
    if (!formData.title.trim()) errors.push('Goal title is required');
    if (formData.title.length > 150) errors.push('Title cannot exceed 150 characters');
    
    return errors;
  };

  const saveGoal = async () => {
    const validationErrors = validateForm();
    if (validationErrors.length > 0) {
      setError(validationErrors.join(', '));
      return;
    }

    try {
      setIsLoading(true);
      setError(null);

      const goalData = {
        goal_type: formData.goal_type,
        title: formData.title.trim(),
        description: null,
        timeline: formData.timeline || null,
        category: formData.category || null
      };

      if (editingId === 'new') {
        await apiCall('/api/career-goals/', {
          method: 'POST',
          body: JSON.stringify(goalData)
        });
      } else {
        await apiCall(`/api/career-goals/${editingId}`, {
          method: 'PUT',
          body: JSON.stringify(goalData)
        });
      }

      await loadGoals();
      setEditingId(null);
      resetForm();
    } catch (err) {
      setError(`Failed to save career goal: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const deleteGoal = async (id) => {
    if (!window.confirm('Are you sure you want to delete this career goal?')) {
      return;
    }

    try {
      setIsLoading(true);
      await apiCall(`/api/career-goals/${id}`, { method: 'DELETE' });
      await loadGoals();
    } catch (err) {
      setError(`Failed to delete career goal: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const getGoalsByType = (type) => {
    return goalsList.filter(goal => goal.goal_type === type);
  };

  if (isLoading && goalsList.length === 0) {
    return <div className="loading">Loading career goals...</div>;
  }

  return (
    <div className="career-goals">
      <div className="goals-header">
        <h3>Career Goals</h3>
        <button 
          className="btn-primary"
          onClick={() => startEdit()}
          disabled={editingId !== null}
        >
          Add Goal
        </button>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {editingId && (
        <div className="goals-form">
          <h4>{editingId === 'new' ? 'Add New Career Goal' : 'Edit Career Goal'}</h4>
          
          <div className="form-group">
            <label>Goal Type *</label>
            <div className="goal-type-selector">
              <label className="goal-type-option">
                <input
                  type="radio"
                  name="goal_type"
                  value="short-term"
                  checked={formData.goal_type === 'short-term'}
                  onChange={(e) => handleInputChange('goal_type', e.target.value)}
                />
                <span className="goal-type-label">Short-term (1-2 Years)</span>
              </label>
              <label className="goal-type-option">
                <input
                  type="radio"
                  name="goal_type"
                  value="long-term"
                  checked={formData.goal_type === 'long-term'}
                  onChange={(e) => handleInputChange('goal_type', e.target.value)}
                />
                <span className="goal-type-label">Long-term (3-5 Years)</span>
              </label>
            </div>
          </div>

          <div className="form-group">
            <label>Goal Title *</label>
            <input
              type="text"
              value={formData.title}
              onChange={(e) => handleInputChange('title', e.target.value)}
              maxLength={150}
              placeholder="e.g. Become a Senior Software Engineer"
            />
            <small>{formData.title.length}/150 characters</small>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Category</label>
              <select
                value={formData.category}
                onChange={(e) => handleInputChange('category', e.target.value)}
              >
                <option value="">Select category...</option>
                {goalCategories.map((category) => (
                  <option key={category} value={category}>
                    {category}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label>Timeline</label>
              <select
                value={formData.timeline}
                onChange={(e) => handleInputChange('timeline', e.target.value)}
              >
                <option value="">Select timeline...</option>
                {timelineOptions[formData.goal_type].map((timeline) => (
                  <option key={timeline} value={timeline}>
                    {timeline}
                  </option>
                ))}
              </select>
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
              onClick={saveGoal}
              disabled={isLoading}
            >
              {isLoading ? 'Saving...' : 'Save'}
            </button>
          </div>
        </div>
      )}

      <div className="goals-tabs">
        <div className="tabs-nav">
          <button
            className={`tab-btn ${activeTab === 'short-term' ? 'active' : ''}`}
            onClick={() => handleTabChange('short-term')}
          >
            Short-term Goals
            <span className="goal-count">{getGoalsByType('short-term').length}</span>
          </button>
          <button
            className={`tab-btn ${activeTab === 'long-term' ? 'active' : ''}`}
            onClick={() => handleTabChange('long-term')}
          >
            Long-term Goals
            <span className="goal-count">{getGoalsByType('long-term').length}</span>
          </button>
        </div>

        <div className="goals-list">
          {getGoalsByType(activeTab).length === 0 ? (
            <div className="empty-state">
              <p>No {activeTab} goals added yet.</p>
              <p>Click "Add Goal" to define your {activeTab === 'short-term' ? '1-2 year' : '3-5 year'} career objectives.</p>
            </div>
          ) : (
            <div className="goals-grid">
              {getGoalsByType(activeTab).map((goal) => (
                <div key={goal.id} className="goal-card">
                  <div className="goal-header">
                    <div className="goal-title-section">
                      <h4>{goal.title}</h4>
                      <div className="goal-meta">
                        {goal.category && (
                          <span className="goal-category">{goal.category}</span>
                        )}
                        {goal.timeline && (
                          <span className="goal-timeline">{goal.timeline}</span>
                        )}
                      </div>
                    </div>
                    <div className="goal-actions">
                      <button 
                        className="btn-secondary btn-small"
                        onClick={() => startEdit(goal)}
                        disabled={editingId !== null}
                      >
                        Edit
                      </button>
                      <button 
                        className="btn-danger btn-small"
                        onClick={() => deleteGoal(goal.id)}
                        disabled={isLoading}
                      >
                        Delete
                      </button>
                    </div>
                  </div>

                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default CareerGoals;