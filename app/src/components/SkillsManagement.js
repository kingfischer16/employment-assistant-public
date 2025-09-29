import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import './SkillsManagement.css';

const MAX_SKILL_NAME_LENGTH = 100;

const SkillsManagement = () => {
  const { apiCall } = useAuth();
  const [skillsList, setSkillsList] = useState([]);
  const [newSkill, setNewSkill] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isAdding, setIsAdding] = useState(false);

  useEffect(() => {
    loadSkills();
  }, []);

  const loadSkills = async () => {
    try {
      setIsLoading(true);
      const data = await apiCall('/api/skills/');
      const skills = data
        .sort((a, b) => (a.skill_name || '').localeCompare(b.skill_name || ''));
      setSkillsList(skills);
    } catch (err) {
      setError(`Failed to load skills: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const validateSkill = (skillName) => {
    const errors = [];
    
    if (!skillName || !skillName.trim()) {
      errors.push('Skill name is required');
      return errors;
    }
    
    const trimmedSkill = skillName.trim();
    if (trimmedSkill.length > MAX_SKILL_NAME_LENGTH) {
      errors.push(`Skill name cannot exceed ${MAX_SKILL_NAME_LENGTH} characters`);
    }
    
    const existingSkill = skillsList.find(
      skill => skill.skill_name && skill.skill_name.toLowerCase() === trimmedSkill.toLowerCase()
    );
    if (existingSkill) {
      errors.push('This skill already exists');
    }
    
    return errors;
  };

  const addSkill = async () => {
    const validationErrors = validateSkill(newSkill);
    if (validationErrors.length > 0) {
      setError(validationErrors.join(', '));
      return;
    }

    try {
      setIsAdding(true);
      setError(null);

      const skillData = {
        skill_name: newSkill.trim(),
        proficiency_level: 'beginner',
        years_experience: 1
      };

      await apiCall('/api/skills/', {
        method: 'POST',
        body: JSON.stringify(skillData)
      });

      await loadSkills();
      setNewSkill('');
    } catch (err) {
      console.error('Add skill error:', err);
      // Handle different error types
      let errorMessage = 'Failed to add skill';
      if (err.message) {
        errorMessage += `: ${err.message}`;
      }
      setError(errorMessage);
    } finally {
      setIsAdding(false);
    }
  };

  const deleteSkill = async (id, skillName) => {
    if (!window.confirm(`Are you sure you want to delete "${skillName}"?`)) {
      return;
    }

    try {
      setIsLoading(true);
      await apiCall(`/api/skills/${id}`, { method: 'DELETE' });
      await loadSkills();
    } catch (err) {
      console.error('Delete skill error:', err);
      setError(`Failed to delete skill: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !isAdding && newSkill.trim()) {
      addSkill();
    }
  };

  if (isLoading && skillsList.length === 0) {
    return <div className="loading">Loading skills...</div>;
  }

  return (
    <div className="skills-management">
      <div className="skills-header">
        <h3>Skills</h3>
        <div className="add-skill-section">
          <input
            type="text"
            value={newSkill}
            onChange={(e) => setNewSkill(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Add a new skill..."
            maxLength={MAX_SKILL_NAME_LENGTH}
            disabled={isAdding}
            className="skill-input"
          />
          <button
            className="btn-primary"
            onClick={addSkill}
            disabled={isAdding || !newSkill.trim()}
          >
            {isAdding ? 'Adding...' : 'Add'}
          </button>
        </div>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      <div className="skills-container">
        {skillsList.length === 0 ? (
          <div className="empty-state">
            <p>No skills added yet.</p>
            <p>Add your first skill above to get started.</p>
          </div>
        ) : (
          <div className="skills-grid">
            {skillsList.map((skill) => (
              <div key={skill.id} className="skill-tag">
                <span className="skill-name">{skill.skill_name}</span>
                <button
                  className="skill-delete"
                  onClick={() => deleteSkill(skill.id, skill.skill_name)}
                  disabled={isLoading}
                  title={`Delete ${skill.skill_name}`}
                >
                  ×
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="skills-summary">
        <small>{skillsList.length} skill{skillsList.length !== 1 ? 's' : ''} added</small>
      </div>
    </div>
  );
};

export default SkillsManagement;