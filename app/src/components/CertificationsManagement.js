import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import './CertificationsManagement.css';

const CertificationsManagement = () => {
  const { apiCall } = useAuth();
  const [certificationsList, setCertificationsList] = useState([]);
  const [editingId, setEditingId] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [formData, setFormData] = useState({
    certification_name: '',
    issuing_organization: '',
    issue_date: '',
    expiry_date: '',
    credential_id: '',
    verification_url: '',
    description: ''
  });

  useEffect(() => {
    loadCertifications();
  }, []);

  const loadCertifications = async () => {
    try {
      setIsLoading(true);
      const data = await apiCall('/api/certifications/');
      const certifications = data
        .sort((a, b) => new Date(b.issue_date || 0) - new Date(a.issue_date || 0));
      setCertificationsList(certifications);
    } catch (err) {
      setError(`Failed to load certifications: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      certification_name: '',
      issuing_organization: '',
      issue_date: '',
      expiry_date: '',
      credential_id: '',
      verification_url: '',
      description: ''
    });
  };

  const startEdit = (certification = null) => {
    if (certification) {
      setEditingId(certification.id);
      setFormData({
        certification_name: certification.certification_name || '',
        issuing_organization: certification.issuing_organization || '',
        issue_date: certification.issue_date || '',
        expiry_date: certification.expiry_date || '',
        credential_id: certification.credential_id || '',
        verification_url: certification.verification_url || '',
        description: certification.description || ''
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

  const validateForm = () => {
    const errors = [];
    
    if (!formData.certification_name.trim()) errors.push('Certification name is required');
    if (!formData.issuing_organization.trim()) errors.push('Issuing organization is required');
    if (!formData.issue_date) errors.push('Issue date is required');
    
    if (formData.certification_name.length > 150) errors.push('Certification name cannot exceed 150 characters');
    if (formData.issuing_organization.length > 150) errors.push('Issuing organization cannot exceed 150 characters');
    if (formData.description.length > 200) errors.push('Description cannot exceed 200 characters');
    
    const issueDate = new Date(formData.issue_date);
    if (issueDate > new Date()) errors.push('Issue date cannot be in the future');
    
    if (formData.expiry_date) {
      const expiryDate = new Date(formData.expiry_date);
      if (expiryDate < issueDate) errors.push('Expiry date cannot be before issue date');
    }
    
    return errors;
  };

  const saveCertification = async () => {
    const validationErrors = validateForm();
    if (validationErrors.length > 0) {
      setError(validationErrors.join(', '));
      return;
    }

    try {
      setIsLoading(true);
      setError(null);

      const certificationData = {
        certification_name: formData.certification_name.trim(),
        issuing_organization: formData.issuing_organization.trim(),
        issue_date: formData.issue_date,
        expiry_date: formData.expiry_date || null,
        credential_id: formData.credential_id.trim() || null,
        verification_url: formData.verification_url.trim() || null,
        description: formData.description.trim() || null
      };

      if (editingId === 'new') {
        await apiCall('/api/certifications/', {
          method: 'POST',
          body: JSON.stringify(certificationData)
        });
      } else {
        await apiCall(`/api/certifications/${editingId}`, {
          method: 'PUT',
          body: JSON.stringify(certificationData)
        });
      }

      await loadCertifications();
      setEditingId(null);
      resetForm();
    } catch (err) {
      setError(`Failed to save certification: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const deleteCertification = async (id) => {
    if (!window.confirm('Are you sure you want to delete this certification?')) {
      return;
    }

    try {
      setIsLoading(true);
      await apiCall(`/api/certifications/${id}`, { method: 'DELETE' });
      await loadCertifications();
    } catch (err) {
      setError(`Failed to delete certification: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'No expiry';
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  const isExpiring = (expiryDate) => {
    if (!expiryDate) return false;
    const expiry = new Date(expiryDate);
    const today = new Date();
    const threeMonths = new Date();
    threeMonths.setMonth(today.getMonth() + 3);
    return expiry <= threeMonths && expiry >= today;
  };

  const isExpired = (expiryDate) => {
    if (!expiryDate) return false;
    return new Date(expiryDate) < new Date();
  };

  if (isLoading && certificationsList.length === 0) {
    return <div className="loading">Loading certifications...</div>;
  }

  return (
    <div className="certifications-management">
      <div className="certifications-header">
        <h3>Certifications</h3>
        <button 
          className="btn-primary"
          onClick={() => startEdit()}
          disabled={editingId !== null}
        >
          Add Certification
        </button>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {editingId && (
        <div className="certifications-form">
          <h4>{editingId === 'new' ? 'Add New Certification' : 'Edit Certification'}</h4>
          
          <div className="form-group">
            <label>Certification Name *</label>
            <input
              type="text"
              value={formData.certification_name}
              onChange={(e) => handleInputChange('certification_name', e.target.value)}
              maxLength={150}
              placeholder="e.g. AWS Certified Solutions Architect"
            />
            <small>{formData.certification_name.length}/150 characters</small>
          </div>

          <div className="form-group">
            <label>Issuing Organization *</label>
            <input
              type="text"
              value={formData.issuing_organization}
              onChange={(e) => handleInputChange('issuing_organization', e.target.value)}
              maxLength={150}
              placeholder="e.g. Amazon Web Services"
            />
            <small>{formData.issuing_organization.length}/150 characters</small>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Issue Date *</label>
              <input
                type="date"
                value={formData.issue_date}
                onChange={(e) => handleInputChange('issue_date', e.target.value)}
                max={new Date().toISOString().split('T')[0]}
              />
            </div>

            <div className="form-group">
              <label>Expiry Date</label>
              <input
                type="date"
                value={formData.expiry_date}
                onChange={(e) => handleInputChange('expiry_date', e.target.value)}
                min={formData.issue_date}
              />
            </div>
          </div>

          <div className="form-group">
            <label>Credential ID</label>
            <input
              type="text"
              value={formData.credential_id}
              onChange={(e) => handleInputChange('credential_id', e.target.value)}
              placeholder="e.g. CERT123456789"
            />
          </div>

          <div className="form-group">
            <label>Verification URL</label>
            <input
              type="url"
              value={formData.verification_url}
              onChange={(e) => handleInputChange('verification_url', e.target.value)}
              placeholder="https://verify.example.com/certificate"
            />
          </div>

          <div className="form-group">
            <label>Description</label>
            <textarea
              value={formData.description}
              onChange={(e) => handleInputChange('description', e.target.value)}
              maxLength={200}
              rows={3}
              placeholder="Brief description of this certification..."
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
              onClick={saveCertification}
              disabled={isLoading}
            >
              {isLoading ? 'Saving...' : 'Save'}
            </button>
          </div>
        </div>
      )}

      <div className="certifications-list">
        {certificationsList.length === 0 ? (
          <div className="empty-state">
            <p>No certifications added yet.</p>
            <p>Click "Add Certification" to get started.</p>
          </div>
        ) : (
          certificationsList.map((certification) => (
            <div key={certification.id} className="certification-card">
              <div className="certification-header-card">
                <div className="certification-info">
                  <h4>{certification.certification_name}</h4>
                  <p className="organization">{certification.issuing_organization}</p>
                  <div className="certification-dates">
                    <p className="issue-date">Issued: {formatDate(certification.issue_date)}</p>
                    {certification.expiry_date && (
                      <p className={`expiry-date ${isExpired(certification.expiry_date) ? 'expired' : isExpiring(certification.expiry_date) ? 'expiring' : ''}`}>
                        {isExpired(certification.expiry_date) ? 'Expired: ' : 'Expires: '}
                        {formatDate(certification.expiry_date)}
                        {isExpiring(certification.expiry_date) && !isExpired(certification.expiry_date) && ' ⚠️'}
                        {isExpired(certification.expiry_date) && ' ❌'}
                      </p>
                    )}
                  </div>
                  {certification.credential_id && (
                    <p className="credential-id">ID: {certification.credential_id}</p>
                  )}
                </div>
                <div className="certification-actions">
                  <button 
                    className="btn-secondary"
                    onClick={() => startEdit(certification)}
                    disabled={editingId !== null}
                  >
                    Edit
                  </button>
                  <button 
                    className="btn-danger"
                    onClick={() => deleteCertification(certification.id)}
                    disabled={isLoading}
                  >
                    Delete
                  </button>
                </div>
              </div>
              {(certification.description || certification.verification_url) && (
                <div className="certification-details">
                  {certification.description && (
                    <p className="description">{certification.description}</p>
                  )}
                  {certification.verification_url && (
                    <p className="verification">
                      <a href={certification.verification_url} target="_blank" rel="noopener noreferrer">
                        Verify Certificate →
                      </a>
                    </p>
                  )}
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default CertificationsManagement;