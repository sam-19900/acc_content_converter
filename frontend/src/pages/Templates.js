import React, { useState, useEffect } from 'react';
import { CloudArrowDown, Trash, Eye, ArrowsLeftRight } from '@phosphor-icons/react';
import { motion, AnimatePresence } from 'framer-motion';
import { toast } from 'sonner';
import { useNavigate } from 'react-router-dom';
import './Templates.css';

const Templates = () => {
  const [templates, setTemplates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [exporting, setExporting] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    fetchTemplates();
  }, []);

  const fetchTemplates = async () => {
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/templates`);
      const data = await response.json();
      setTemplates(data.templates);
    } catch (error) {
      console.error('Error fetching templates:', error);
      toast.error('Failed to load templates');
    } finally {
      setLoading(false);
    }
  };

  const handleExportFromACC = async () => {
    setExporting(true);
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/acc/export`, {
        method: 'POST'
      });
      const data = await response.json();
      toast.success(`Exported ${data.count} templates from ACC`);
      fetchTemplates();
    } catch (error) {
      console.error('Error exporting from ACC:', error);
      toast.error('Failed to export templates');
    } finally {
      setExporting(false);
    }
  };

  const handleDelete = async (templateId) => {
    if (!window.confirm('Are you sure you want to delete this template?')) {
      return;
    }

    try {
      await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/templates/${templateId}`, {
        method: 'DELETE'
      });
      toast.success('Template deleted');
      fetchTemplates();
    } catch (error) {
      console.error('Error deleting template:', error);
      toast.error('Failed to delete template');
    }
  };

  const handleConvert = (templateId) => {
    navigate(`/conversion/${templateId}`);
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <div>
          <h1 className="page-title" data-testid="templates-title">Templates</h1>
          <p className="page-description">Manage your ACC templates and content blocks</p>
        </div>
        <button
          className="btn btn-primary"
          onClick={handleExportFromACC}
          disabled={exporting}
          data-testid="export-acc-btn"
        >
          {exporting ? (
            <>
              <div className="loading-spinner"></div>
              Exporting...
            </>
          ) : (
            <>
              <CloudArrowDown size={20} weight="bold" />
              Export from ACC
            </>
          )}
        </button>
      </div>

      {loading ? (
        <div className="loading-container">
          <div className="loading-spinner"></div>
        </div>
      ) : templates.length === 0 ? (
        <div className="empty-state" data-testid="empty-templates">
          <div className="empty-state-icon">
            <CloudArrowDown size={64} style={{ opacity: 0.5 }} />
          </div>
          <h3 className="empty-state-title">No Templates Found</h3>
          <p className="empty-state-description">
            Export templates from Adobe Campaign Classic to get started
          </p>
          <button className="btn btn-primary" onClick={handleExportFromACC}>
            <CloudArrowDown size={20} weight="bold" />
            Export from ACC
          </button>
        </div>
      ) : (
        <div className="templates-grid" data-testid="templates-grid">
          <AnimatePresence>
            {templates.map((template) => (
              <motion.div
                key={template.id}
                className="template-card"
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
                data-testid={`template-card-${template.id}`}
              >
                <div className="template-card-header">
                  <div className="template-info">
                    <h3 className="template-name">{template.name}</h3>
                    <p className="template-description">{template.description}</p>
                  </div>
                  <div className={`status-badge ${template.status}`}>
                    {template.status}
                  </div>
                </div>

                <div className="template-meta">
                  <div className="meta-item">
                    <span className="meta-label">Source:</span>
                    <span className="meta-value">{template.source.toUpperCase()}</span>
                  </div>
                  <div className="meta-item">
                    <span className="meta-label">ID:</span>
                    <span className="meta-value">{template.id}</span>
                  </div>
                </div>

                <div className="template-actions">
                  <button
                    className="btn-icon"
                    onClick={() => handleConvert(template.id)}
                    title="Convert to LIQUID"
                    data-testid={`convert-btn-${template.id}`}
                  >
                    <ArrowsLeftRight size={18} />
                  </button>
                  <button
                    className="btn-icon btn-icon-danger"
                    onClick={() => handleDelete(template.id)}
                    title="Delete template"
                    data-testid={`delete-btn-${template.id}`}
                  >
                    <Trash size={18} />
                  </button>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
        </div>
      )}
    </div>
  );
};

export default Templates;
