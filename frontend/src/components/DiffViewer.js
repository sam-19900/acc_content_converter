import React from 'react';
import { motion } from 'framer-motion';
import './DiffViewer.css';

const DiffViewer = ({ original, converted, hasConverted }) => {
  return (
    <div className="diff-viewer" data-testid="diff-viewer">
      <div className="diff-panel">
        <div className="diff-header acc-header">
          <span className="diff-label">Adobe Campaign Classic</span>
          <span className="diff-badge acc-badge">ACC Scriptlets</span>
        </div>
        <div className="diff-content">
          <pre className="code-block" data-testid="original-code">
            <code>{original}</code>
          </pre>
        </div>
      </div>

      <div className="diff-divider">
        <motion.div
          className="divider-line"
          initial={{ scaleY: 0 }}
          animate={{ scaleY: 1 }}
          transition={{ duration: 0.5 }}
        />
      </div>

      <div className="diff-panel">
        <div className="diff-header braze-header">
          <span className="diff-label">Braze LIQUID</span>
          <span className="diff-badge braze-badge">LIQUID Syntax</span>
        </div>
        <div className="diff-content">
          {hasConverted ? (
            <motion.pre
              className="code-block converted"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.5 }}
              data-testid="converted-code"
            >
              <code>{converted}</code>
            </motion.pre>
          ) : (
            <div className="diff-placeholder" data-testid="placeholder">
              <div className="placeholder-icon">⚡</div>
              <div className="placeholder-text">Click "Convert" to transform ACC scriptlets to LIQUID</div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default DiffViewer;
