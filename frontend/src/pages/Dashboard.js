import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { 
  Code, 
  CheckCircle, 
  Clock, 
  CloudArrowUp,
  ArrowRight,
  TrendUp
} from '@phosphor-icons/react';
import { motion } from 'framer-motion';
import './Dashboard.css';

const Dashboard = () => {
  const [stats, setStats] = useState({
    total_templates: 0,
    pending: 0,
    converted: 0,
    uploaded: 0,
    total_migrations: 0
  });
  const [migrations, setMigrations] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStats();
    fetchMigrations();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/stats`);
      const data = await response.json();
      setStats(data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchMigrations = async () => {
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/migrations`);
      const data = await response.json();
      setMigrations(data.migrations.slice(0, 5));
    } catch (error) {
      console.error('Error fetching migrations:', error);
    }
  };

  const statCards = [
    {
      label: 'Total Templates',
      value: stats.total_templates,
      icon: Code,
      color: '#18181B',
      bgColor: '#F1F5F9'
    },
    {
      label: 'Pending',
      value: stats.pending,
      icon: Clock,
      color: '#F59E0B',
      bgColor: '#FEF3C7'
    },
    {
      label: 'Converted',
      value: stats.converted,
      icon: CheckCircle,
      color: '#3B82F6',
      bgColor: '#DBEAFE'
    },
    {
      label: 'Uploaded',
      value: stats.uploaded,
      icon: CloudArrowUp,
      color: '#10B981',
      bgColor: '#D1FAE5'
    }
  ];

  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title" data-testid="dashboard-title">Migration Dashboard</h1>
        <p className="page-description">Monitor your Adobe Campaign Classic to Braze migration</p>
      </div>

      {loading ? (
        <div className="loading-container">
          <div className="loading-spinner"></div>
        </div>
      ) : (
        <>
          <div className="bento-grid" data-testid="stats-grid">
            {statCards.map((stat, index) => {
              const Icon = stat.icon;
              return (
                <motion.div
                  key={stat.label}
                  className="stat-card"
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.1 }}
                  data-testid={`stat-card-${stat.label.toLowerCase().replace(' ', '-')}`}
                >
                  <div className="stat-icon" style={{ background: stat.bgColor, color: stat.color }}>
                    <Icon size={24} weight="duotone" />
                  </div>
                  <div className="stat-value">{stat.value}</div>
                  <div className="stat-label">{stat.label}</div>
                </motion.div>
              );
            })}
          </div>

          <div className="dashboard-grid">
            <div className="card recent-activity" data-testid="recent-migrations-card">
              <div className="card-header">
                <div>
                  <h2 className="card-title">Recent Migrations</h2>
                  <p className="card-description">Latest template conversions and uploads</p>
                </div>
                <Link to="/templates" className="view-all-link">
                  View All <ArrowRight size={16} />
                </Link>
              </div>
              
              {migrations.length === 0 ? (
                <div className="empty-state-small">
                  <TrendUp size={32} style={{ opacity: 0.3, margin: '0 auto' }} />
                  <p className="text-muted text-sm">No migrations yet</p>
                </div>
              ) : (
                <div className="migration-list">
                  {migrations.map((migration) => (
                    <motion.div
                      key={migration.id}
                      className="migration-item"
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      data-testid={`migration-${migration.id}`}
                    >
                      <div className="migration-icon">
                        {migration.action === 'convert' ? (
                          <CheckCircle size={20} weight="fill" style={{ color: '#3B82F6' }} />
                        ) : (
                          <CloudArrowUp size={20} weight="fill" style={{ color: '#10B981' }} />
                        )}
                      </div>
                      <div className="migration-details">
                        <div className="migration-title">{migration.template_name}</div>
                        <div className="migration-meta">
                          <span className="migration-action">{migration.action}</span>
                          <span className="migration-time">
                            {new Date(migration.timestamp).toLocaleString()}
                          </span>
                        </div>
                      </div>
                      <div className={`status-badge ${migration.status}`}>
                        {migration.status}
                      </div>
                    </motion.div>
                  ))}
                </div>
              )}
            </div>

            <div className="quick-actions-card" data-testid="quick-actions-card">
              <h2 className="card-title mb-4">Quick Actions</h2>
              
              <Link to="/templates" className="action-button" data-testid="export-templates-btn">
                <div className="action-icon" style={{ background: '#FEE2E2', color: '#E31C2D' }}>
                  <Code size={24} weight="duotone" />
                </div>
                <div>
                  <div className="action-title">Export from ACC</div>
                  <div className="action-description">Fetch templates from Adobe Campaign</div>
                </div>
              </Link>

              <Link to="/conversion" className="action-button" data-testid="convert-templates-btn">
                <div className="action-icon" style={{ background: '#DBEAFE', color: '#3B82F6' }}>
                  <CheckCircle size={24} weight="duotone" />
                </div>
                <div>
                  <div className="action-title">Convert Templates</div>
                  <div className="action-description">Transform ACC to LIQUID syntax</div>
                </div>
              </Link>

              <Link to="/config" className="action-button" data-testid="configure-apis-btn">
                <div className="action-icon" style={{ background: '#F3E8FF', color: '#9333EA' }}>
                  <CloudArrowUp size={24} weight="duotone" />
                </div>
                <div>
                  <div className="action-title">Configure APIs</div>
                  <div className="action-description">Set up ACC and Braze credentials</div>
                </div>
              </Link>
            </div>
          </div>
        </>
      )}
    </div>
  );
};

export default Dashboard;
