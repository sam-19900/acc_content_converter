import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { ArrowsLeftRight, CloudArrowUp, Check } from '@phosphor-icons/react';
import { motion, AnimatePresence } from 'framer-motion';
import { toast } from 'sonner';
import DiffViewer from '../components/DiffViewer';
import './Conversion.css';

const Conversion = () => {
  const { id } = useParams();
  const [template, setTemplate] = useState(null);
  const [templates, setTemplates] = useState([]);
  const [selectedTemplateId, setSelectedTemplateId] = useState(id || '');
  const [converting, setConverting] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [conversionLog, setConversionLog] = useState([]);

  useEffect(() => {
    fetchTemplates();
  }, []);

  useEffect(() => {
    if (selectedTemplateId) {
      fetchTemplate(selectedTemplateId);
    }
  }, [selectedTemplateId]);

  const fetchTemplates = async () => {
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/templates`);
      const data = await response.json();
      setTemplates(data.templates);
      
      if (!selectedTemplateId && data.templates.length > 0) {
        setSelectedTemplateId(data.templates[0].id);
      }
    } catch (error) {
      console.error('Error fetching templates:', error);
    }
  };

  const fetchTemplate = async (templateId) => {
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/templates/${templateId}`);
      const data = await response.json();
      setTemplate(data);
      if (data.conversion_log) {
        setConversionLog(data.conversion_log);
      }
    } catch (error) {
      console.error('Error fetching template:', error);
      toast.error('Failed to load template');
    }
  };

  const handleConvert = async () => {
    if (!selectedTemplateId) {
      toast.error('Please select a template');
      return;
    }

    setConverting(true);
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/convert`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ template_id: selectedTemplateId })
      });
      const data = await response.json();
      
      toast.success(`Converted ${data.changes_count} scriptlets successfully`);
      setConversionLog(data.log);
      fetchTemplate(selectedTemplateId);
    } catch (error) {
      console.error('Error converting template:', error);
      toast.error('Failed to convert template');
    } finally {
      setConverting(false);
    }
  };

  const handleUploadToBraze = async () => {
    if (!template?.converted_content) {
      toast.error('Please convert the template first');
      return;
    }

    setUploading(true);
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/braze/upload`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ template_id: selectedTemplateId })
      });
      const data = await response.json();
      
      toast.success(`Uploaded to Braze: ${data.braze_block_id}`);
      fetchTemplate(selectedTemplateId);
    } catch (error) {
      console.error('Error uploading to Braze:', error);
      toast.error('Failed to upload to Braze');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="page-container conversion-page">
      <div className="page-header">
        <div>
          <h1 className="page-title" data-testid="conversion-title">Template Conversion</h1>
          <p className="page-description">Convert ACC scriptlets to Braze LIQUID syntax</p>
        </div>
        <div className="header-actions">
          <button
            className="btn btn-primary"
            onClick={handleConvert}
            disabled={converting || !selectedTemplateId}
            data-testid="convert-btn"
          >
            {converting ? (
              <>
                <div className="loading-spinner"></div>
                Converting...
              </>
            ) : (
              <>
                <ArrowsLeftRight size={20} weight="bold" />
                Convert
              </>
            )}
          </button>
          <button
            className="btn btn-success"
            onClick={handleUploadToBraze}
            disabled={uploading || !template?.converted_content}
            data-testid="upload-braze-btn"
          >
            {uploading ? (
              <>
                <div className="loading-spinner"></div>
                Uploading...
              </>
            ) : (
              <>
                <CloudArrowUp size={20} weight="bold" />
                Upload to Braze
              </>
            )}
          </button>
        </div>
      </div>

      <div className="conversion-controls" data-testid="template-selector">
        <label className="form-label">Select Template</label>
        <select
          className="form-input template-select"
          value={selectedTemplateId}
          onChange={(e) => setSelectedTemplateId(e.target.value)}
        >
          <option value="">Choose a template...</option>
          {templates.map((tpl) => (
            <option key={tpl.id} value={tpl.id}>
              {tpl.name} ({tpl.status})
            </option>
          ))}
        </select>
      </div>

      {template && (
        <>
          <DiffViewer
            original={template.content}
            converted={template.converted_content || ''}
            hasConverted={!!template.converted_content}
          />

          {conversionLog.length > 0 && (
            <motion.div
              className="conversion-log-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              data-testid="conversion-log"
            >
              <h3 className="log-title">
                <Check size={20} weight="bold" style={{ color: '#10B981' }} />
                Conversion Log ({conversionLog.length} changes)
              </h3>
              <div className="log-list">
                <AnimatePresence>
                  {conversionLog.map((log, index) => (
                    <motion.div
                      key={index}
                      className="log-item"
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: index * 0.05 }}
                    >
                      <div className="log-index">{index + 1}</div>
                      <div className="log-content">
                        <div className="log-description">{log.description}</div>
                        <div className="log-codes">
                          <code className="log-from">{log.from}</code>
                          <ArrowsLeftRight size={14} style={{ color: '#64748B' }} />
                          <code className="log-to">{log.to}</code>
                        </div>
                      </div>
                    </motion.div>
                  ))}
                </AnimatePresence>
              </div>
            </motion.div>
          )}
        </>
      )}

      {!template && selectedTemplateId && (
        <div className="loading-container">
          <div className="loading-spinner"></div>
        </div>
      )}

      {!selectedTemplateId && templates.length === 0 && (
        <div className="empty-state">
          <h3 className="empty-state-title">No Templates Available</h3>
          <p className="empty-state-description">
            Export templates from ACC first to start converting
          </p>
        </div>
      )}
    </div>
  );
};

export default Conversion;
