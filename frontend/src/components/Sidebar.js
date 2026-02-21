import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { 
  ChartBar, 
  Code, 
  CloudArrowUp, 
  GearSix,
  List,
  ArrowsLeftRight,
  CalendarCheck
} from '@phosphor-icons/react';
import './Sidebar.css';

const Sidebar = () => {
  const location = useLocation();
  const [collapsed, setCollapsed] = useState(false);

  const navItems = [
    { path: '/dashboard', label: 'Dashboard', icon: ChartBar },
    { path: '/templates', label: 'Templates', icon: Code },
    { path: '/conversion', label: 'Conversion', icon: ArrowsLeftRight },
    { path: '/batch-jobs', label: 'Batch Jobs', icon: CalendarCheck },
    { path: '/config', label: 'Configuration', icon: GearSix },
  ];

  return (
    <aside className={`sidebar ${collapsed ? 'collapsed' : ''}`}>
      <div className="sidebar-header">
        <div className="logo">
          <div className="logo-icon">
            <ArrowsLeftRight size={28} weight="duotone" />
          </div>
          {!collapsed && <span className="logo-text">ACC → Braze</span>}
        </div>
      </div>

      <nav className="sidebar-nav">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path || 
                          (item.path === '/conversion' && location.pathname.startsWith('/conversion'));
          
          return (
            <Link
              key={item.path}
              to={item.path}
              className={`nav-item ${isActive ? 'active' : ''}`}
              data-testid={`nav-${item.label.toLowerCase()}`}
            >
              <Icon size={24} weight={isActive ? 'fill' : 'regular'} />
              {!collapsed && <span>{item.label}</span>}
            </Link>
          );
        })}
      </nav>

      <button
        className="collapse-toggle"
        onClick={() => setCollapsed(!collapsed)}
        data-testid="sidebar-collapse-toggle"
      >
        <List size={24} />
      </button>
    </aside>
  );
};

export default Sidebar;
