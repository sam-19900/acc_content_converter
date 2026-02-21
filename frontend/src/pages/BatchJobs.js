import React, { useState, useEffect } from 'react';
import { Clock, Plus, X, CheckCircle, XCircle, Spinner } from '@phosphor-icons/react';
import { motion, AnimatePresence } from 'framer-motion';
import { toast } from 'sonner';
import './BatchJobs.css';

const BatchJobs = () => {
  const [jobs, setJobs] = useState([]);
  const [templates, setTemplates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    template_ids: [],
    schedule_type: 'immediate',
    schedule_time: '',
    cron_expression: '0 0 * * *',
    auto_upload: false
  });

  useEffect(() => {
    fetchJobs();
    fetchTemplates();
    
    // Poll for job updates every 5 seconds
    const interval = setInterval(fetchJobs, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchJobs = async () => {
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/batch-jobs`);
      const data = await response.json();
      setJobs(data.jobs);
    } catch (error) {
      console.error('Error fetching jobs:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchTemplates = async () => {
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/templates`);
      const data = await response.json();
      setTemplates(data.templates);
    } catch (error) {
      console.error('Error fetching templates:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (formData.template_ids.length === 0) {
      toast.error('Please select at least one template');
      return;
    }

    try {
      const payload = {
        ...formData,
        schedule_time: formData.schedule_time ? new Date(formData.schedule_time).toISOString() : null
      };

      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/batch-jobs`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const data = await response.json();
      toast.success(`Batch job "${formData.name}" created successfully`);
      setShowCreateModal(false);
      resetForm();
      fetchJobs();
    } catch (error) {
      console.error('Error creating job:', error);
      toast.error('Failed to create batch job');
    }
  };

  const handleCancel = async (jobId) => {
    if (!window.confirm('Are you sure you want to cancel this job?')) {
      return;
    }

    try {
      await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/batch-jobs/${jobId}`, {
        method: 'DELETE'
      });
      toast.success('Job cancelled');
      fetchJobs();
    } catch (error) {
      console.error('Error cancelling job:', error);
      toast.error('Failed to cancel job');
    }
  };

  const resetForm = () => {
    setFormData({
      name: '',
      template_ids: [],
      schedule_type: 'immediate',
      schedule_time: '',
      cron_expression: '0 0 * * *',
      auto_upload: false
    });
  };

  const handleTemplateToggle = (templateId) => {
    setFormData(prev => ({
      ...prev,
      template_ids: prev.template_ids.includes(templateId)
        ? prev.template_ids.filter(id => id !== templateId)
        : [...prev.template_ids, templateId]
    }));
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle size={20} weight="fill" style={{ color: '#10B981' }} />;
      case 'failed':
        return <XCircle size={20} weight="fill" style={{ color: '#EF4444' }} />;
      case 'running':
        return <Spinner size={20} style={{ color: '#3B82F6', animation: 'spin 1s linear infinite' }} />;
      default:
        return <Clock size={20} style={{ color: '#F59E0B' }} />;
    }
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <div>
          <h1 className="page-title" data-testid="batch-jobs-title">Batch Jobs</h1>
          <p className="page-description">Schedule and manage large-scale template migrations</p>
        </div>
        <button
          className="btn btn-primary"
          onClick={() => setShowCreateModal(true)}
          data-testid="create-job-btn"
        >
          <Plus size={20} weight="bold" />
          Create Batch Job
        </button>
      </div>

      {loading ? (
        <div className="loading-container">
          <div className="loading-spinner"></div>
        </div>
      ) : jobs.length === 0 ? (
        <div className="empty-state" data-testid="empty-jobs">
          <Clock size={64} style={{ opacity: 0.5 }} />
          <h3 className="empty-state-title">No Batch Jobs</h3>
          <p className="empty-state-description">
            Create a batch job to process multiple templates at once
          </p>
          <button className="btn btn-primary" onClick={() => setShowCreateModal(true)}>
            <Plus size={20} weight="bold" />
            Create Batch Job
          </button>
        </div>
      ) : (
        <div className="jobs-list" data-testid="jobs-list">
          <AnimatePresence>
            {jobs.map((job) => (
              <motion.div
                key={job.id}
                className="job-card"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                data-testid={`job-card-${job.id}`}
              >
                <div className="job-header">
                  <div className="job-title-section">
                    {getStatusIcon(job.status)}
                    <div>
                      <h3 className="job-name">{job.name}</h3>
                      <p className="job-meta">
                        {job.schedule_type} • {job.total_templates} templates
                      </p>
                    </div>
                  </div>
                  <div className={`status-badge ${job.status}`}>
                    {job.status}
                  </div>
                </div>

                {job.status === 'running' && (
                  <div className="job-progress">
                    <div className="progress-bar">
                      <div 
                        className="progress-fill"
                        style={{ width: `${job.progress}%` }}
                      ></div>
                    </div>
                    <div className="progress-text">
                      {job.completed_templates} / {job.total_templates} completed ({job.progress}%)
                    </div>
                  </div>
                )}

                <div className="job-stats">
                  <div className="stat">
                    <span className="stat-label">Created:</span>
                    <span className="stat-value">
                      {new Date(job.created_at).toLocaleString()}
                    </span>
                  </div>
                  {job.started_at && (
                    <div className="stat">
                      <span className="stat-label">Started:</span>
                      <span className="stat-value">
                        {new Date(job.started_at).toLocaleString()}
                      </span>
                    </div>
                  )}
                  {job.completed_at && (
                    <div className="stat">
                      <span className="stat-label">Completed:</span>
                      <span className="stat-value">
                        {new Date(job.completed_at).toLocaleString()}
                      </span>
                    </div>
                  )}
                </div>

                {job.status === 'completed' && (
                  <div className="job-results">
                    <span className="result-success">
                      ✓ {job.completed_templates} successful
                    </span>
                    {job.failed_templates > 0 && (
                      <span className="result-failed">
                        ✗ {job.failed_templates} failed
                      </span>
                    )}
                  </div>
                )}

                {job.status === 'pending' && (
                  <button
                    className="btn btn-secondary"
                    onClick={() => handleCancel(job.id)}
                    data-testid={`cancel-btn-${job.id}`}
                  >
                    <X size={18} />
                    Cancel Job
                  </button>
                )}
              </motion.div>
            ))}
          </AnimatePresence>
        </div>
      )}

      {/* Create Job Modal */}
      <AnimatePresence>
        {showCreateModal && (
          <motion.div
            className="modal-overlay"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setShowCreateModal(false)}
          >
            <motion.div
              className="modal-content"
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              onClick={(e) => e.stopPropagation()}
              data-testid="create-job-modal"
            >
              <div className="modal-header">
                <h2>Create Batch Job</h2>
                <button
                  className="modal-close"
                  onClick={() => setShowCreateModal(false)}
                >
                  <X size={24} />
                </button>
              </div>

              <form onSubmit={handleSubmit}>
                <div className="form-group">
                  <label className="form-label">Job Name</label>
                  <input
                    type="text"
                    className="form-input"
                    placeholder="e.g., Weekly template migration"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    required
                    data-testid="job-name-input"
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Schedule Type</label>
                  <select
                    className="form-input"
                    value={formData.schedule_type}
                    onChange={(e) => setFormData({ ...formData, schedule_type: e.target.value })}
                    data-testid="schedule-type-select"
                  >
                    <option value="immediate">Immediate</option>
                    <option value="scheduled">Scheduled (One-time)</option>
                    <option value="recurring">Recurring (Cron)</option>
                  </select>
                </div>

                {formData.schedule_type === 'scheduled' && (
                  <div className="form-group">
                    <label className="form-label">Schedule Time</label>
                    <input
                      type="datetime-local"
                      className="form-input"
                      value={formData.schedule_time}
                      onChange={(e) => setFormData({ ...formData, schedule_time: e.target.value })}
                      required
                      data-testid="schedule-time-input"
                    />
                  </div>
                )}

                {formData.schedule_type === 'recurring' && (
                  <div className="form-group">
                    <label className="form-label">Cron Expression</label>
                    <input
                      type="text"
                      className="form-input"
                      placeholder="0 0 * * * (Daily at midnight)"
                      value={formData.cron_expression}
                      onChange={(e) => setFormData({ ...formData, cron_expression: e.target.value })}
                      data-testid="cron-input"
                    />
                    <p className="form-hint">Format: minute hour day month day_of_week</p>
                  </div>
                )}

                <div className="form-group">
                  <label className="checkbox-label">
                    <input
                      type="checkbox"
                      checked={formData.auto_upload}
                      onChange={(e) => setFormData({ ...formData, auto_upload: e.target.checked })}
                      data-testid="auto-upload-checkbox"
                    />
                    <span>Auto-upload to Braze after conversion</span>
                  </label>
                </div>

                <div className="form-group">
                  <label className="form-label">
                    Select Templates ({formData.template_ids.length} selected)
                  </label>
                  <div className="template-list">
                    {templates.map((template) => (
                      <label key={template.id} className="template-checkbox">
                        <input
                          type="checkbox"
                          checked={formData.template_ids.includes(template.id)}
                          onChange={() => handleTemplateToggle(template.id)}
                          data-testid={`template-checkbox-${template.id}`}
                        />
                        <span>
                          <strong>{template.name}</strong>
                          <span className={`status-badge ${template.status}`}>
                            {template.status}
                          </span>
                        </span>
                      </label>
                    ))}
                  </div>
                </div>

                <div className="modal-actions">
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={() => setShowCreateModal(false)}
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="btn btn-primary"
                    data-testid="submit-job-btn"
                  >
                    Create Job
                  </button>
                </div>
              </form>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default BatchJobs;
