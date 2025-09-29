import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import TabComponent from '../components/TabComponent';
import ErrorBoundary from '../components/ErrorBoundary';
import './Pages.css';

const ApplicationDetail = () => {
  const { jobId } = useParams();
  const navigate = useNavigate();
  const { token } = useAuth();
  const [jobData, setJobData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);
  const [evaluations, setEvaluations] = useState([]);
  const [selectedEvaluationId, setSelectedEvaluationId] = useState(null); // Track which evaluation to display
  const [loadingEvaluations, setLoadingEvaluations] = useState(false);
  const [generatingEvaluation, setGeneratingEvaluation] = useState(false);
  const [evaluationError, setEvaluationError] = useState('');
  const [tokenBalance, setTokenBalance] = useState(null); // Track user's token balance

  // Cover letter state
  const [coverLetters, setCoverLetters] = useState([]);
  const [selectedCoverLetterId, setSelectedCoverLetterId] = useState(null);
  const [loadingCoverLetters, setLoadingCoverLetters] = useState(false);
  const [generatingCoverLetter, setGeneratingCoverLetter] = useState(false);
  const [coverLetterError, setCoverLetterError] = useState('');
  const [editingCoverLetter, setEditingCoverLetter] = useState(false);
  const [editedContent, setEditedContent] = useState('');
  const [coverLetterOptions, setCoverLetterOptions] = useState({
    style: 'professional',
    length_words: 150
  });

  // CV state
  const [cvs, setCvs] = useState([]);
  const [selectedCVId, setSelectedCVId] = useState(null);
  const [loadingCVs, setLoadingCVs] = useState(false);
  const [generatingCV, setGeneratingCV] = useState(false);
  const [cvError, setCvError] = useState('');

  // Global generation state to prevent concurrent requests
  const isAnyGenerationInProgress = generatingEvaluation || generatingCoverLetter || generatingCV;
  const [editingCV, setEditingCV] = useState(false);
  const [editedCVContent, setEditedCVContent] = useState('');
  const [cvOptions, setCvOptions] = useState({
    career_level: 'Mid-Career Professional',
    length_pages: 1
  });

  // URL import state
  const [importUrl, setImportUrl] = useState('');
  const [importLoading, setImportLoading] = useState(false);
  const [importError, setImportError] = useState('');

  const isNewJob = jobId === 'new';

  useEffect(() => {
    if (!isNewJob) {
      fetchJobData();
      fetchEvaluations();
      fetchCoverLetters();
      fetchCVs();
    } else {
      setJobData({
        title: '',
        company: '',
        description: '',
        company_url: ''
      });
      setLoading(false);
    }
    // Always fetch token balance
    fetchTokenBalance();
  }, [jobId]);

  const fetchJobData = async () => {
    try {
      const response = await fetch(`http://localhost:8000/api/applications/${jobId}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        setJobData(data);
      } else {
        setError('Failed to load job application');
      }
    } catch (err) {
      setError('Failed to connect to server');
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    setSaving(true);
    setError('');

    try {
      const url = isNewJob 
        ? 'http://localhost:8000/api/applications/'
        : `http://localhost:8000/api/applications/${jobId}`;
      
      const method = isNewJob ? 'POST' : 'PUT';

      const response = await fetch(url, {
        method: method,
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(jobData)
      });

      if (response.ok) {
        const savedData = await response.json();
        if (isNewJob) {
          navigate(`/applications/${savedData.id}`);
        } else {
          setJobData(savedData);
        }
      } else {
        const errorData = await response.json();
        setError(errorData.detail || 'Failed to save job application');
      }
    } catch (err) {
      setError('Failed to connect to server');
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm('Are you sure you want to delete this job application?')) {
      return;
    }

    try {
      const response = await fetch(`http://localhost:8000/api/applications/${jobId}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        navigate('/applications');
      } else {
        setError('Failed to delete job application');
      }
    } catch (err) {
      setError('Failed to connect to server');
    }
  };

  const handleInputChange = (field, value) => {
    setJobData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const fetchEvaluations = async () => {
    if (isNewJob) return;
    
    setLoadingEvaluations(true);
    setEvaluationError('');
    
    try {
      const response = await fetch(`http://localhost:8000/api/evaluations/${jobId}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        const evaluations = data.evaluations || [];
        setEvaluations(evaluations);
        // Set selectedEvaluationId to the most recent evaluation (by created_at)
        if (evaluations.length > 0) {
          const mostRecentEvaluation = evaluations.reduce((prev, current) => 
            new Date(prev.created_at) > new Date(current.created_at) ? prev : current
          );
          setSelectedEvaluationId(mostRecentEvaluation.id);
        }
      } else {
        const errorData = await response.json();
        setEvaluationError(errorData.detail || 'Failed to load evaluations');
      }
    } catch (err) {
      setEvaluationError('Failed to connect to server');
    } finally {
      setLoadingEvaluations(false);
    }
  };

  const fetchTokenBalance = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/users/me', {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        setTokenBalance(data.token_balance);
      } else {
        // Don't show error for token balance fetch failure
        console.warn('Failed to fetch token balance');
      }
    } catch (err) {
      console.warn('Failed to fetch token balance:', err);
    }
  };

  const generateEvaluation = async () => {
    if (isNewJob) {
      setEvaluationError('Please save the job description first before generating an evaluation.');
      return;
    }

    // Prevent concurrent generation requests
    if (isAnyGenerationInProgress) {
      setEvaluationError('Another generation is already in progress. Please wait.');
      return;
    }

    setGeneratingEvaluation(true);
    setEvaluationError('');

    try {
      const response = await fetch('http://localhost:8000/api/evaluations/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          job_description_id: jobId
        })
      });

      if (response.ok) {
        const data = await response.json();
        if (data && data.id) {
          setEvaluations(prev => [data, ...prev]); // Add new evaluation to the beginning
          setSelectedEvaluationId(data.id); // Show the new evaluation
          // Update token balance (decrease by 1)
          if (tokenBalance !== null) {
            setTokenBalance(prev => Math.max(0, prev - 1));
          }
        } else {
          setEvaluationError('Invalid response from server');
        }
      } else {
        let errorMessage = 'Failed to generate evaluation';
        try {
          const errorData = await response.json();
          errorMessage = errorData.detail || errorData.message || errorMessage;
        } catch (parseError) {
          console.warn('Could not parse error response:', parseError);
        }
        setEvaluationError(errorMessage);
      }
    } catch (err) {
      console.error('Evaluation generation error:', err);
      setEvaluationError('Failed to connect to server. Please check your internet connection.');
    } finally {
      setGeneratingEvaluation(false);
    }
  };

  const formatEvaluationContent = (content) => {
    try {
      if (!content || typeof content !== 'string') {
        return <p>No content available</p>;
      }

      return content.split('\n').map((line, index) => {
        if (line.startsWith('#')) {
          const match = line.match(/^#+/);
          const level = match ? match[0].length : 1;
          const text = line.replace(/^#+\s*/, '');
          const Tag = `h${Math.min(level + 1, 6)}`; // h2-h6
          return <Tag key={index} className="evaluation-heading">{text}</Tag>;
        } else if (line.startsWith('**') && line.endsWith('**')) {
          const text = line.replace(/^\*\*|\*\*$/g, '');
          return <div key={index} className="evaluation-bold">{text}</div>;
        } else if (line.startsWith('- ')) {
          const text = line.replace(/^- /, '');
          return <div key={index} className="evaluation-bullet">• {text}</div>;
        } else if (line.trim() === '') {
          return <br key={index} />;
        } else {
          return <p key={index} className="evaluation-text">{line}</p>;
        }
      });
    } catch (error) {
      console.error('Error formatting evaluation content:', error);
      return <p className="error-text">Error displaying content</p>;
    }
  };

  // Cover letter functions
  const fetchCoverLetters = async () => {
    if (isNewJob) return;

    setLoadingCoverLetters(true);
    setCoverLetterError('');

    try {
      const response = await fetch(`http://localhost:8000/api/cover-letters/${jobId}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        const coverLetters = data.cover_letters || [];
        setCoverLetters(coverLetters);
        // Set selectedCoverLetterId to the most recent cover letter
        if (coverLetters.length > 0) {
          const mostRecentCoverLetter = coverLetters.reduce((prev, current) =>
            new Date(prev.created_at) > new Date(current.created_at) ? prev : current
          );
          setSelectedCoverLetterId(mostRecentCoverLetter.id);
        }
      } else {
        const errorData = await response.json();
        setCoverLetterError(errorData.detail || 'Failed to load cover letters');
      }
    } catch (err) {
      setCoverLetterError('Failed to connect to server');
    } finally {
      setLoadingCoverLetters(false);
    }
  };

  const generateCoverLetter = async () => {
    if (isNewJob) {
      setCoverLetterError('Please save the job description first before generating a cover letter.');
      return;
    }

    // Prevent concurrent generation requests
    if (isAnyGenerationInProgress) {
      setCoverLetterError('Another generation is already in progress. Please wait.');
      return;
    }

    setGeneratingCoverLetter(true);
    setCoverLetterError('');

    try {
      const response = await fetch('http://localhost:8000/api/cover-letters/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          job_description_id: jobId,
          style: coverLetterOptions.style,
          length_words: coverLetterOptions.length_words
        })
      });

      if (response.ok) {
        const data = await response.json();
        if (data && data.id) {
          setCoverLetters(prev => [data, ...prev]);
          setSelectedCoverLetterId(data.id);
          // Update token balance (decrease by 1)
          if (tokenBalance !== null) {
            setTokenBalance(prev => Math.max(0, prev - 1));
          }
        } else {
          setCoverLetterError('Invalid response from server');
        }
      } else {
        let errorMessage = 'Failed to generate cover letter';
        try {
          const errorData = await response.json();
          errorMessage = errorData.detail || errorData.message || errorMessage;
        } catch (parseError) {
          console.warn('Could not parse error response:', parseError);
        }
        setCoverLetterError(errorMessage);
      }
    } catch (err) {
      console.error('Cover letter generation error:', err);
      setCoverLetterError('Failed to connect to server. Please check your internet connection.');
    } finally {
      setGeneratingCoverLetter(false);
    }
  };

  const saveCoverLetterEdit = async () => {
    const currentCoverLetter = coverLetters.find(cl => cl.id === selectedCoverLetterId);
    if (!currentCoverLetter || !editedContent.trim()) return;

    try {
      const response = await fetch(`http://localhost:8000/api/cover-letters/${selectedCoverLetterId}`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          output_content: editedContent.trim()
        })
      });

      if (response.ok) {
        const updatedCoverLetter = await response.json();
        setCoverLetters(prev =>
          prev.map(cl => cl.id === selectedCoverLetterId ? updatedCoverLetter : cl)
        );
        setEditingCoverLetter(false);
        setEditedContent('');
      } else {
        const errorData = await response.json();
        setCoverLetterError(errorData.detail || 'Failed to save changes');
      }
    } catch (err) {
      setCoverLetterError('Failed to connect to server');
    }
  };

  const copyCoverLetterToClipboard = async (content) => {
    try {
      await navigator.clipboard.writeText(content);
      // Show success feedback
      setCoverLetterError('');
      // You could add a toast notification here
      console.log('Cover letter copied to clipboard successfully');
    } catch (err) {
      console.error('Failed to copy to clipboard:', err);
      setCoverLetterError('Failed to copy to clipboard. Please select and copy manually.');
    }
  };

  const downloadPDF = async (endpoint, itemId, defaultFilename, errorSetter, itemType) => {
    try {
      const response = await fetch(`http://localhost:8000/api/${endpoint}/${itemId}/pdf`, {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;

        // Extract filename from Content-Disposition header
        const contentDisposition = response.headers.get('Content-Disposition');
        let filename = defaultFilename;
        if (contentDisposition) {
          // Handle both quoted and unquoted filenames
          const matches = contentDisposition.match(/filename[*]?=['"]?([^'";]+)['"]?/i);
          if (matches && matches[1]) {
            filename = matches[1].trim();
          }
        }

        link.download = filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);

        errorSetter('');
        console.log(`${itemType} PDF downloaded successfully`);
      } else {
        const errorData = await response.json();
        errorSetter(errorData.detail || 'Failed to download PDF');
      }
    } catch (err) {
      console.error(`Failed to download ${itemType} PDF:`, err);
      errorSetter('Failed to download PDF. Please try again.');
    }
  };

  const downloadCoverLetterPDF = async (coverLetterId) => {
    await downloadPDF('cover-letters', coverLetterId, 'CoverLetter.pdf', setCoverLetterError, 'cover letter');
  };

  const handleCoverLetterOptionsChange = (field, value) => {
    setCoverLetterOptions(prev => ({
      ...prev,
      [field]: value
    }));
  };

  // CV functions
  const fetchCVs = async () => {
    if (isNewJob) return;

    setLoadingCVs(true);
    setCvError('');

    try {
      const response = await fetch(`http://localhost:8000/api/cvs/${jobId}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        const cvs = data.cvs || [];
        setCvs(cvs);
        // Set selectedCVId to the most recent CV
        if (cvs.length > 0) {
          const mostRecentCV = cvs.reduce((prev, current) =>
            new Date(prev.created_at) > new Date(current.created_at) ? prev : current
          );
          setSelectedCVId(mostRecentCV.id);
        }
      } else {
        const errorData = await response.json();
        setCvError(errorData.detail || 'Failed to load CVs');
      }
    } catch (err) {
      setCvError('Failed to connect to server');
    } finally {
      setLoadingCVs(false);
    }
  };

  const generateCV = async () => {
    if (isNewJob) {
      setCvError('Please save the job description first before generating a CV.');
      return;
    }

    // Prevent concurrent generation requests
    if (isAnyGenerationInProgress) {
      setCvError('Another generation is already in progress. Please wait.');
      return;
    }

    setGeneratingCV(true);
    setCvError('');

    try {
      const response = await fetch('http://localhost:8000/api/cvs/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          job_description_id: jobId,
          career_level: cvOptions.career_level,
          length_pages: cvOptions.length_pages
        })
      });

      if (response.ok) {
        const data = await response.json();
        if (data && data.id) {
          setCvs(prev => [data, ...prev]);
          setSelectedCVId(data.id);
          // Update token balance (decrease by 1)
          if (tokenBalance !== null) {
            setTokenBalance(prev => Math.max(0, prev - 1));
          }
        } else {
          setCvError('Invalid response from server');
        }
      } else {
        let errorMessage = 'Failed to generate CV';
        try {
          const errorData = await response.json();
          errorMessage = errorData.detail || errorData.message || errorMessage;
        } catch (parseError) {
          console.warn('Could not parse error response:', parseError);
        }
        setCvError(errorMessage);
      }
    } catch (err) {
      console.error('CV generation error:', err);
      setCvError('Failed to connect to server. Please check your internet connection.');
    } finally {
      setGeneratingCV(false);
    }
  };

  const saveCVEdit = async () => {
    const currentCV = cvs.find(cv => cv.id === selectedCVId);
    if (!currentCV || !editedCVContent.trim()) return;

    try {
      const response = await fetch(`http://localhost:8000/api/cvs/${selectedCVId}`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          output_content: editedCVContent.trim()
        })
      });

      if (response.ok) {
        const updatedCV = await response.json();
        setCvs(prev =>
          prev.map(cv => cv.id === selectedCVId ? updatedCV : cv)
        );
        setEditingCV(false);
        setEditedCVContent('');
      } else {
        const errorData = await response.json();
        setCvError(errorData.detail || 'Failed to save changes');
      }
    } catch (err) {
      setCvError('Failed to connect to server');
    }
  };

  const copyCVToClipboard = async (content) => {
    try {
      await navigator.clipboard.writeText(content);
      // Show success feedback
      setCvError('');
      console.log('CV copied to clipboard successfully');
    } catch (err) {
      console.error('Failed to copy to clipboard:', err);
      setCvError('Failed to copy to clipboard. Please select and copy manually.');
    }
  };

  const downloadCVPDF = async (cvId) => {
    await downloadPDF('cvs', cvId, 'CV.pdf', setCvError, 'CV');
  };

  const handleCVOptionsChange = (field, value) => {
    setCvOptions(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleImportFromUrl = async () => {
    if (!importUrl.trim()) {
      setImportError('Please enter a URL');
      return;
    }

    setImportLoading(true);
    setImportError('');

    try {
      // Use the existing job creation endpoint with import_from_url parameter
      const response = await fetch('http://localhost:8000/api/applications/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          title: jobData?.title || '',
          company: jobData?.company || '',
          description: jobData?.description || '',
          company_url: jobData?.company_url || '',
          import_from_url: importUrl.trim()
        })
      });

      if (response.ok) {
        const data = await response.json();

        // Update job data with imported content
        setJobData({
          title: data.title,
          company: data.company,
          description: data.description,
          company_url: data.company_url,
          job_url: data.job_url
        });

        // Clear import fields and redirect to the created job
        setImportUrl('');
        setImportError('');

        // Navigate to the created job
        window.location.href = `/applications/${data.id}`;
      } else {
        const errorData = await response.json();
        // Handle validation errors properly
        if (errorData.detail && Array.isArray(errorData.detail)) {
          const errorMessages = errorData.detail.map(err => err.msg).join(', ');
          setImportError(`Validation error: ${errorMessages}`);
        } else {
          setImportError(errorData.message || errorData.detail || 'Failed to import from URL');
        }
      }
    } catch (err) {
      setImportError('Failed to connect to server');
    } finally {
      setImportLoading(false);
    }
  };

  // Move form JSX directly into tabs array instead of creating component functions
  const jobDescriptionTabContent = (
    <div className="job-description-form">
      {/* URL Import Section */}
      <div className="url-import-section">
        <h4>Import from URL</h4>
        <p>Enter a job posting URL to automatically import the job description.</p>

        <div className="url-import-form">
          <div className="form-group">
            <label htmlFor="import-url">Job Posting URL</label>
            <div style={{ display: 'flex', gap: '10px' }}>
              <input
                type="url"
                id="import-url"
                value={importUrl}
                onChange={(e) => setImportUrl(e.target.value)}
                placeholder="https://linkedin.com/jobs/view/12345... or company job URL"
                style={{ flex: 1 }}
                disabled={importLoading}
              />
              <button
                type="button"
                className="btn-secondary"
                onClick={handleImportFromUrl}
                disabled={importLoading || !importUrl.trim()}
              >
                {importLoading ? 'Importing...' : 'Get Description'}
              </button>
            </div>
          </div>

          {importError && (
            <div className="error-message">{importError}</div>
          )}
        </div>

        <hr style={{ margin: '20px 0' }} />
        <h4>Or enter manually:</h4>
      </div>

      <div className="form-group">
        <label htmlFor="title">Job Title *</label>
        <input
          type="text"
          id="title"
          value={jobData?.title || ''}
          onChange={(e) => handleInputChange('title', e.target.value)}
          maxLength="100"
          placeholder="e.g. Senior Data Scientist"
        />
      </div>

      <div className="form-group">
        <label htmlFor="company">Company *</label>
        <input
          type="text"
          id="company"
          value={jobData?.company || ''}
          onChange={(e) => handleInputChange('company', e.target.value)}
          maxLength="100"
          placeholder="e.g. TechCorp Inc."
        />
      </div>

      <div className="form-group">
        <label htmlFor="company_url">Company URL</label>
        <input
          type="url"
          id="company_url"
          value={jobData?.company_url || ''}
          onChange={(e) => handleInputChange('company_url', e.target.value)}
          placeholder="https://company.com"
        />
      </div>

      {jobData?.job_url && (
        <div className="form-group">
          <label htmlFor="job_url">Job Posting URL</label>
          <input
            type="url"
            id="job_url"
            value={jobData.job_url}
            onChange={(e) => handleInputChange('job_url', e.target.value)}
            placeholder="URL where this job was imported from"
          />
          <small style={{ color: '#666', fontSize: '12px' }}>
            This job description was imported from the above URL
          </small>
        </div>
      )}

      <div className="form-group">
        <label htmlFor="description">Job Description *</label>
        <textarea
          id="description"
          value={jobData?.description || ''}
          onChange={(e) => handleInputChange('description', e.target.value)}
          maxLength="8000"
          rows="10"
          placeholder="Paste the full job description here..."
        />
      </div>

      <div className="form-actions">
        <button className="btn-secondary" onClick={() => navigate('/applications')}>
          Cancel
        </button>
        <button 
          className="btn-primary" 
          onClick={handleSave}
          disabled={saving || !jobData?.title?.trim() || !jobData?.company?.trim() || !jobData?.description?.trim()}
        >
          {saving ? 'Saving...' : 'Save'}
        </button>
      </div>
      
      {!isNewJob && (
        <div className="danger-zone">
          <h4>Danger Zone</h4>
          <p>This action cannot be undone. This will permanently delete this job application.</p>
          <button className="btn-danger" onClick={handleDelete}>
            Delete Application
          </button>
        </div>
      )}
    </div>
  );

  const evaluationTabContent = (
    <div className="generation-tab">
      <h3>Job Fit Evaluation</h3>
      <p>AI-powered analysis of how well your experience matches this job.</p>
      
      {isNewJob ? (
        <div className="info-message">
          <p>Please save the job description first to generate an evaluation.</p>
        </div>
      ) : (
        <div className="evaluation-controls">
          <button
            className="btn-primary"
            onClick={generateEvaluation}
            disabled={isAnyGenerationInProgress}
          >
            {isAnyGenerationInProgress
              ? (generatingEvaluation ? 'Generating Evaluation...' : 'Another generation in progress...')
              : 'Generate New Evaluation'
            }
          </button>
          <p className="cost-info">
            Cost: 1 token
            {tokenBalance !== null && ` (${tokenBalance} remaining)`}
          </p>
        </div>
      )}

      {evaluationError && (
        <div className="error-message">{evaluationError}</div>
      )}

      {loadingEvaluations ? (
        <div className="loading">Loading evaluations...</div>
      ) : evaluations.length === 0 ? (
        !isNewJob && (
          <div className="empty-state">
            <p>No evaluations generated yet. Click "Generate New Evaluation" to get AI-powered analysis of your job fit.</p>
          </div>
        )
      ) : (
        <div className="single-evaluation-display">
          {evaluations.length > 1 && (
            <div className="version-selector">
              <label htmlFor="evaluationSelect">View Evaluation: </label>
              <select 
                id="evaluationSelect"
                value={selectedEvaluationId || ''}
                onChange={(e) => setSelectedEvaluationId(e.target.value)}
              >
                {evaluations
                  .sort((a, b) => new Date(b.created_at) - new Date(a.created_at)) // Sort by creation time descending
                  .map((evaluation, index) => (
                    <option key={evaluation.id} value={evaluation.id}>
                      Version {evaluation.version} ({new Date(evaluation.created_at).toLocaleDateString()} {new Date(evaluation.created_at).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'})})
                    </option>
                  ))
                }
              </select>
            </div>
          )}
          
          {(() => {
            const currentEvaluation = evaluations.find(evaluation => evaluation.id === selectedEvaluationId);
            return currentEvaluation ? (
              <div className="evaluation-item">
                <div className="evaluation-header">
                  <h4>Job Fit Evaluation - Version {currentEvaluation.version}</h4>
                  <div className="evaluation-meta">
                    <span className="evaluation-date">
                      {new Date(currentEvaluation.created_at).toLocaleDateString()} at {new Date(currentEvaluation.created_at).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'})}
                    </span>
                  </div>
                </div>
                <div className="evaluation-content">
                  {formatEvaluationContent(currentEvaluation.output_content)}
                </div>
              </div>
            ) : null;
          })()}
        </div>
      )}
    </div>
  );

  const cvTabContent = (
    <div className="generation-tab">
      <h3>Tailored CV</h3>
      <p>Generate a CV optimized for this specific position.</p>
      {isNewJob ? (
        <div className="info-message">
          <p>Please save the job description first to generate a CV.</p>
        </div>
      ) : (
        <div className="cv-controls">
          <div className="generation-options">
            <div className="form-group">
              <label htmlFor="careerLevelSelect">Career Level</label>
              <select
                id="careerLevelSelect"
                value={cvOptions.career_level}
                onChange={(e) => handleCVOptionsChange('career_level', e.target.value)}
              >
                <option value="Entry-Level">Entry-Level</option>
                <option value="Mid-Career Professional">Mid-Career Professional</option>
                <option value="Senior">Senior</option>
                <option value="Manager">Manager</option>
                <option value="Executive">Executive</option>
              </select>
            </div>
            <div className="form-group">
              <label htmlFor="lengthPagesSelect">CV Length</label>
              <select
                id="lengthPagesSelect"
                value={cvOptions.length_pages}
                onChange={(e) => handleCVOptionsChange('length_pages', parseInt(e.target.value))}
              >
                <option value={1}>1 page</option>
                <option value={2}>2 pages</option>
                <option value={3}>3 pages</option>
              </select>
            </div>
          </div>
          <button
            className="btn-primary"
            onClick={generateCV}
            disabled={isAnyGenerationInProgress}
          >
            {isAnyGenerationInProgress
              ? (generatingCV ? 'Generating CV...' : 'Another generation in progress...')
              : 'Generate CV'
            }
          </button>
          <p className="cost-info">
            Cost: 1 token
            {tokenBalance !== null && ` (${tokenBalance} remaining)`}
          </p>
        </div>
      )}
      {cvError && (
        <div className="error-message">{cvError}</div>
      )}
      {loadingCVs ? (
        <div className="loading">Loading CVs...</div>
      ) : cvs.length === 0 ? (
        !isNewJob && (
          <div className="empty-state">
            <p>No CVs generated yet. Click "Generate CV" to create one.</p>
          </div>
        )
      ) : (
        <div className="cv-display">
          {cvs.length > 1 && (
            <div className="version-selector">
              <label htmlFor="cvSelect">View CV: </label>
              <select
                id="cvSelect"
                value={selectedCVId || ''}
                onChange={(e) => setSelectedCVId(e.target.value)}
              >
                {cvs
                  .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
                  .map((cv) => (
                    <option key={cv.id} value={cv.id}>
                      Version {cv.version} ({new Date(cv.created_at).toLocaleDateString()} {new Date(cv.created_at).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'})})
                      {cv.has_been_edited ? ' (Edited)' : ''}
                    </option>
                  ))
                }
              </select>
            </div>
          )}
          {(() => {
            const currentCV = cvs.find(cv => cv.id === selectedCVId);
            return currentCV ? (
              <div className="cv-item">
                <div className="cv-header">
                  <h4>
                    CV - Version {currentCV.version}
                    {currentCV.has_been_edited && <span className="edited-tag">(Edited)</span>}
                  </h4>
                  <div className="cv-meta">
                    <span className="cv-date">
                      {new Date(currentCV.created_at).toLocaleDateString()} at {new Date(currentCV.created_at).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'})}
                    </span>
                    <span className="cv-career-level">Career Level: {currentCV.career_level}</span>
                    <span className="cv-length">Length: {currentCV.length_pages} page{currentCV.length_pages > 1 ? 's' : ''}</span>
                  </div>
                </div>
                <div className="cv-content">
                  {editingCV && selectedCVId === currentCV.id ? (
                    <div className="edit-mode">
                      <textarea
                        value={editedCVContent}
                        onChange={(e) => setEditedCVContent(e.target.value)}
                        rows="15"
                        placeholder="Edit your CV content..."
                      />
                      <div className="edit-actions">
                        <button className="btn-secondary" onClick={() => {
                          setEditingCV(false);
                          setEditedCVContent('');
                        }}>
                          Cancel
                        </button>
                        <button className="btn-primary" onClick={saveCVEdit}>
                          Save Changes
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div className="view-mode">
                      <pre className="cv-text">{currentCV.output_content}</pre>
                      <div className="cv-actions">
                        <button
                          className="btn-secondary"
                          onClick={() => {
                            setEditingCV(true);
                            setEditedCVContent(currentCV.output_content);
                          }}
                        >
                          Edit CV
                        </button>
                        <button
                          className="btn-secondary"
                          onClick={() => copyCVToClipboard(currentCV.output_content)}
                        >
                          Copy to Clipboard
                        </button>
                        <button
                          className="btn-primary"
                          onClick={() => downloadCVPDF(currentCV.id)}
                        >
                          Download PDF
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ) : (
              <div className="empty-state">
                <p>No CV selected.</p>
              </div>
            );
          })()}
        </div>
      )}
    </div>
  );

  const coverLetterTabContent = (
    <div className="generation-tab">
      <h3>Cover Letter</h3>
      <p>Generate a personalized cover letter for this application.</p>

      {isNewJob ? (
        <div className="info-message">
          <p>Please save the job description first to generate a cover letter.</p>
        </div>
      ) : (
        <div className="cover-letter-controls">
          <div className="generation-options">
            <div className="form-group">
              <label htmlFor="styleSelect">Style</label>
              <select
                id="styleSelect"
                value={coverLetterOptions.style}
                onChange={(e) => handleCoverLetterOptionsChange('style', e.target.value)}
              >
                <option value="professional">Professional</option>
                <option value="enthusiastic">Enthusiastic</option>
                <option value="creative">Creative</option>
              </select>
            </div>
            <div className="form-group">
              <label htmlFor="lengthSelect">Length</label>
              <select
                id="lengthSelect"
                value={coverLetterOptions.length_words}
                onChange={(e) => handleCoverLetterOptionsChange('length_words', parseInt(e.target.value))}
              >
                <option value={50}>Very Short (50-100 words)</option>
                <option value={100}>Short (100-150 words)</option>
                <option value={150}>Medium (150-200 words)</option>
                <option value={200}>Long (200-250 words)</option>
              </select>
            </div>
          </div>
          <button
            className="btn-primary"
            onClick={generateCoverLetter}
            disabled={isAnyGenerationInProgress}
          >
            {isAnyGenerationInProgress
              ? (generatingCoverLetter ? 'Generating Cover Letter...' : 'Another generation in progress...')
              : 'Generate Cover Letter'
            }
          </button>
          <p className="cost-info">
            Cost: 1 token
            {tokenBalance !== null && ` (${tokenBalance} remaining)`}
          </p>
        </div>
      )}

      {coverLetterError && (
        <div className="error-message">{coverLetterError}</div>
      )}

      {loadingCoverLetters ? (
        <div className="loading">Loading cover letters...</div>
      ) : coverLetters.length === 0 ? (
        !isNewJob && (
          <div className="empty-state">
            <p>No cover letters generated yet. Click "Generate Cover Letter" to create one.</p>
          </div>
        )
      ) : (
        <div className="cover-letter-display">
          {coverLetters.length > 1 && (
            <div className="version-selector">
              <label htmlFor="coverLetterSelect">View Cover Letter: </label>
              <select
                id="coverLetterSelect"
                value={selectedCoverLetterId || ''}
                onChange={(e) => setSelectedCoverLetterId(e.target.value)}
              >
                {coverLetters
                  .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
                  .map((coverLetter) => (
                    <option key={coverLetter.id} value={coverLetter.id}>
                      Version {coverLetter.version} ({new Date(coverLetter.created_at).toLocaleDateString()} {new Date(coverLetter.created_at).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'})})
                      {coverLetter.has_been_edited ? ' (Edited)' : ''}
                    </option>
                  ))
                }
              </select>
            </div>
          )}

          {(() => {
            const currentCoverLetter = coverLetters.find(cl => cl.id === selectedCoverLetterId);
            return currentCoverLetter ? (
              <div className="cover-letter-item">
                <div className="cover-letter-header">
                  <h4>
                    Cover Letter - Version {currentCoverLetter.version}
                    {currentCoverLetter.has_been_edited && <span className="edited-tag">(Edited)</span>}
                  </h4>
                  <div className="cover-letter-meta">
                    <span className="cover-letter-date">
                      {new Date(currentCoverLetter.created_at).toLocaleDateString()} at {new Date(currentCoverLetter.created_at).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'})}
                    </span>
                    <span className="cover-letter-style">Style: {currentCoverLetter.style}</span>
                    <span className="cover-letter-length">Length: {currentCoverLetter.length_words} words</span>
                  </div>
                </div>

                <div className="cover-letter-actions">
                  <button
                    className="btn-primary"
                    onClick={() => copyCoverLetterToClipboard(currentCoverLetter.output_content)}
                  >
                    Copy to Clipboard
                  </button>
                  <button
                    className="btn-secondary"
                    onClick={() => {
                      setEditingCoverLetter(true);
                      setEditedContent(currentCoverLetter.output_content);
                    }}
                    disabled={editingCoverLetter}
                  >
                    Edit
                  </button>
                  <button
                    className="btn-primary"
                    onClick={() => downloadCoverLetterPDF(currentCoverLetter.id)}
                  >
                    Download PDF
                  </button>
                </div>

                <div className="cover-letter-content">
                  {editingCoverLetter ? (
                    <div className="edit-mode">
                      <textarea
                        value={editedContent}
                        onChange={(e) => setEditedContent(e.target.value)}
                        rows="15"
                        className="cover-letter-editor"
                        maxLength={10000}
                      />
                      <div className="character-count">
                        {editedContent.length}/10,000 characters
                        {editedContent.length < 20 && <span className="error"> (minimum 20)</span>}
                        {editedContent.length > 10000 && <span className="error"> (exceeds maximum)</span>}
                      </div>
                      <div className="edit-actions">
                        <button
                          className="btn-primary"
                          onClick={saveCoverLetterEdit}
                          disabled={editedContent.length < 20 || editedContent.length > 10000}
                        >
                          Save Changes
                        </button>
                        <button
                          className="btn-secondary"
                          onClick={() => {
                            setEditingCoverLetter(false);
                            setEditedContent('');
                          }}
                        >
                          Cancel
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div className="cover-letter-text">
                      {currentCoverLetter.output_content.split('\n').map((line, index) => (
                        <p key={index}>{line}</p>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ) : null;
          })()}
        </div>
      )}
    </div>
  );

  if (loading) {
    return (
      <div className="page-container">
        <div className="loading">Loading job application...</div>
      </div>
    );
  }

  const tabs = [
    { label: 'Job Description', content: jobDescriptionTabContent },
    { label: 'Evaluation', content: evaluationTabContent },
    { label: 'CV', content: cvTabContent },
    { label: 'Cover Letter', content: coverLetterTabContent }
  ];

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>{isNewJob ? 'New Job Application' : jobData?.title || 'Job Application'}</h1>
        <p>{isNewJob ? 'Create a new job application' : jobData?.company}</p>
        {isAnyGenerationInProgress && (
          <div className="global-generation-indicator">
            <span className="loading-spinner">⏳</span>
            AI generation in progress - please wait...
          </div>
        )}
      </div>

      {error && <div className="error-message">{error}</div>}

      <ErrorBoundary>
        <TabComponent tabs={tabs} />
      </ErrorBoundary>
    </div>
  );
};

export default ApplicationDetail;