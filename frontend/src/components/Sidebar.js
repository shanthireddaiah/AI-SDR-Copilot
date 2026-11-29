import React from 'react';
import { NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const Sidebar = () => {
  const { user } = useAuth();

  return (
    <aside className="app-sidebar">
      {/* Brand Header */}
      <div className="sidebar-header">
        <NavLink to="/dashboard" className="sidebar-brand">
          <div className="brand-icon">
            <i className="bi bi-cpu-fill"></i>
          </div>
          <div>
            <span className="brand-text">AI SDR Copilot</span>
            <span className="brand-badge">Enterprise</span>
          </div>
        </NavLink>
      </div>

      {/* Navigation Sections */}
      <nav className="sidebar-nav">
        <div className="nav-section-title">Overview</div>
        <NavLink
          to="/dashboard"
          className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
        >
          <i className="bi bi-grid-1x2-fill"></i>
          <span>Dashboard</span>
        </NavLink>

        <div className="nav-section-title">Knowledge & RAG</div>
        <NavLink
          to="/documents"
          className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
        >
          <i className="bi bi-folder2-open"></i>
          <span>Documents & RAG</span>
        </NavLink>
        <NavLink
          to="/chat"
          className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
        >
          <i className="bi bi-chat-dots-fill"></i>
          <span>AI Research Chat</span>
        </NavLink>

        <div className="nav-section-title">Account Intelligence</div>
        <NavLink
          to="/research"
          className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
        >
          <i className="bi bi-buildings"></i>
          <span>Company Research</span>
        </NavLink>
        <NavLink
          to="/reports"
          className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
        >
          <i className="bi bi-file-earmark-text-fill"></i>
          <span>Research Reports</span>
        </NavLink>
        <NavLink
          to="/outreach"
          className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
        >
          <i className="bi bi-send-fill"></i>
          <span>AI Outreach</span>
        </NavLink>

        <div className="nav-section-title">Workspace</div>
        <NavLink
          to="/settings"
          className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
        >
          <i className="bi bi-gear-fill"></i>
          <span>Settings</span>
        </NavLink>
      </nav>

      {/* User Footer */}
      <div className="sidebar-footer">
        <div className="d-flex align-items-center justify-content-between">
          <div className="d-flex align-items-center gap-2 overflow-hidden">
            <div
              className="rounded-circle bg-primary text-white d-flex align-items-center justify-content-center fw-bold"
              style={{ width: '32px', height: '32px', fontSize: '13px', flexShrink: 0 }}
            >
              {user?.username ? user.username.charAt(0).toUpperCase() : 'U'}
            </div>
            <div className="text-truncate">
              <div className="text-white small fw-semibold text-truncate">{user?.username || 'User'}</div>
              <div className="text-muted" style={{ fontSize: '11px' }}>{user?.role === 'admin' ? 'Administrator' : 'SDR Specialist'}</div>
            </div>
          </div>
          <NavLink to="/settings" className="text-muted text-decoration-none hover-white">
            <i className="bi bi-sliders2"></i>
          </NavLink>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
