import React from 'react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const TopNavbar = ({ title = 'AI SDR Copilot' }) => {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();

  return (
    <header className="top-navbar">
      <div className="d-flex align-items-center gap-3">
        <h5 className="mb-0 fw-bold text-truncate" style={{ fontSize: '18px' }}>
          {title}
        </h5>
        <span className="badge rounded-pill bg-primary-subtle text-primary border border-primary-subtle px-2 py-1" style={{ fontSize: '11px' }}>
          RAG Active
        </span>
      </div>

      <div className="d-flex align-items-center gap-3">
        {/* Dark / Light Mode Switch */}
        <button
          className="btn btn-enterprise-secondary p-2"
          onClick={toggleTheme}
          title={theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
          style={{ width: '38px', height: '38px', justifyContent: 'center' }}
        >
          <i className={`bi ${theme === 'dark' ? 'bi-sun-fill text-warning' : 'bi-moon-stars-fill text-secondary'}`}></i>
        </button>

        {/* User Menu */}
        <div className="dropdown">
          <button
            className="btn btn-enterprise-secondary d-flex align-items-center gap-2 py-1 px-2"
            type="button"
            data-bs-toggle="dropdown"
            aria-expanded="false"
          >
            <div
              className="rounded-circle bg-primary text-white d-flex align-items-center justify-content-center fw-bold"
              style={{ width: '28px', height: '28px', fontSize: '12px' }}
            >
              {user?.username ? user.username.charAt(0).toUpperCase() : 'U'}
            </div>
            <span className="d-none d-md-inline small fw-semibold">{user?.username}</span>
            <i className="bi bi-chevron-down small text-muted"></i>
          </button>
          <ul className="dropdown-menu dropdown-menu-end shadow-sm border mt-1">
            <li className="px-3 py-2 border-bottom">
              <div className="small fw-bold">{user?.username}</div>
              <div className="text-muted" style={{ fontSize: '11px' }}>{user?.email || 'enterprise@sdr-copilot.internal'}</div>
            </li>
            <li>
              <a className="dropdown-item py-2 small" href="/settings">
                <i className="bi bi-person me-2"></i>Profile & API Keys
              </a>
            </li>
            <li><hr className="dropdown-divider my-1" /></li>
            <li>
              <button className="dropdown-item py-2 small text-danger" onClick={logout}>
                <i className="bi bi-box-arrow-right me-2"></i>Sign Out
              </button>
            </li>
          </ul>
        </div>
      </div>
    </header>
  );
};

export default TopNavbar;
