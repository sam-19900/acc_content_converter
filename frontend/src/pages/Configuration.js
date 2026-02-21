import React, { useState, useEffect } from 'react';
import { FloppyDisk } from '@phosphor-icons/react';
import { toast } from 'sonner';
import './Configuration.css';

const Configuration = () => {
  const [config, setConfig] = useState({
    acc_endpoint: '',
    acc_client_id: '',
    acc_client_secret: '',
    braze_api_key: '',
    braze_rest_endpoint: '',
    notification_email: '',
    resend_api_key: ''
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    fetchConfig();
  }, []);

  const fetchConfig = async () => {
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/config`);
      const data = await response.json();
      setConfig(data);
    } catch (error) {
      console.error('Error fetching config:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    setConfig({
      ...config,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);

    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/config`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(config)
      });
      
      if (response.ok) {
        toast.success('Configuration saved successfully');
      } else {
        throw new Error('Failed to save configuration');
      }
    } catch (error) {
      console.error('Error saving config:', error);
      toast.error('Failed to save configuration');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="page-container">
        <div className="loading-container">
          <div className="loading-spinner"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title" data-testid="config-title">API Configuration</h1>
        <p className="page-description">Configure your Adobe Campaign Classic and Braze API credentials</p>
      </div>

      <div className="config-container">
        <div className="config-notice" data-testid="mock-notice">
          <div className="notice-icon">ℹ️</div>
          <div>
            <div className="notice-title">Mock Mode Enabled</div>
            <div className="notice-description">
              This app is running in mock mode. API credentials are stored but not used for actual API calls.
              In production, these would connect to real ACC and Braze endpoints.
            </div>
          </div>
        </div>

        <form onSubmit={handleSubmit} data-testid="config-form">
          <div className="config-section">
            <h2 className="section-title">Adobe Campaign Classic</h2>
            <p className="section-description">Configure your ACC API credentials for template export</p>

            <div className="form-group">
              <label className="form-label" htmlFor="acc_endpoint">ACC API Endpoint</label>
              <input
                id="acc_endpoint"
                name="acc_endpoint"
                type="url"
                className="form-input"
                placeholder="https://your-instance.campaign.adobe.com"
                value={config.acc_endpoint}
                onChange={handleChange}
                data-testid="acc-endpoint-input"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="acc_client_id">Client ID</label>
              <input
                id="acc_client_id"
                name="acc_client_id"
                type="text"
                className="form-input"
                placeholder="Your ACC client ID"
                value={config.acc_client_id}
                onChange={handleChange}
                data-testid="acc-client-id-input"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="acc_client_secret">Client Secret</label>
              <input
                id="acc_client_secret"
                name="acc_client_secret"
                type="password"
                className="form-input"
                placeholder="Your ACC client secret"
                value={config.acc_client_secret}
                onChange={handleChange}
                data-testid="acc-client-secret-input"
              />
            </div>
          </div>

          <div className="config-section">
            <h2 className="section-title">Braze</h2>
            <p className="section-description">Configure your Braze API credentials for content upload</p>

            <div className="form-group">
              <label className="form-label" htmlFor="braze_rest_endpoint">Braze REST Endpoint</label>
              <input
                id="braze_rest_endpoint"
                name="braze_rest_endpoint"
                type="url"
                className="form-input"
                placeholder="https://rest.iad-01.braze.com"
                value={config.braze_rest_endpoint}
                onChange={handleChange}
                data-testid="braze-endpoint-input"
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="braze_api_key">API Key</label>
              <input
                id="braze_api_key"
                name="braze_api_key"
                type="password"
                className="form-input"
                placeholder="Your Braze API key"
                value={config.braze_api_key}
                onChange={handleChange}
                data-testid="braze-api-key-input"
              />
            </div>
          </div>

          <div className="config-section">
            <h2 className="section-title">Email Notifications</h2>
            <p className="section-description">Configure email alerts for batch job completion</p>

            <div className="form-group">
              <label className="form-label" htmlFor="notification_email">Notification Email</label>
              <input
                id="notification_email"
                name="notification_email"
                type="email"
                className="form-input"
                placeholder="your-email@company.com"
                value={config.notification_email}
                onChange={handleChange}
                data-testid="notification-email-input"
              />
              <p className="form-hint">Receive emails when batch jobs complete or fail</p>
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="resend_api_key">Resend API Key</label>
              <input
                id="resend_api_key"
                name="resend_api_key"
                type="password"
                className="form-input"
                placeholder="re_xxxxxxxxxxxxxxxx"
                value={config.resend_api_key}
                onChange={handleChange}
                data-testid="resend-api-key-input"
              />
              <p className="form-hint">Get your API key from <a href="https://resend.com/api-keys" target="_blank" rel="noopener noreferrer" style={{color: '#3B82F6'}}>resend.com/api-keys</a></p>
            </div>
          </div>

          <div className="form-actions">
            <button
              type="submit"
              className="btn btn-primary"
              disabled={saving}
              data-testid="save-config-btn"
            >
              {saving ? (
                <>
                  <div className="loading-spinner"></div>
                  Saving...
                </>
              ) : (
                <>
                  <FloppyDisk size={20} weight="bold" />
                  Save Configuration
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default Configuration;
