import React, { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const LoginPage = () => {
  const [identifier, setIdentifier] = useState('shanthi');
  const [password, setPassword] = useState('Reddaiah@3059');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await login(identifier.trim(), password);
      navigate('/dashboard');
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.error || 'Invalid credentials. Please verify username and password.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="d-flex align-items-center justify-content-center min-vh-100 bg-page p-3">
      <div className="enterprise-card p-4 p-md-5" style={{ width: '100%', maxWidth: '440px' }}>
        <div className="text-center mb-4">
          <div className="brand-icon mx-auto mb-3" style={{ width: '48px', height: '48px', fontSize: '24px' }}>
            <i className="bi bi-cpu-fill"></i>
          </div>
          <h4 className="fw-bold mb-1">Sign in to AI SDR Copilot</h4>
          <p className="text-muted small">Enterprise AI Company Research & Document Intelligence</p>
        </div>

        {error && (
          <div className="alert alert-danger py-2 small mb-3">
            <i className="bi bi-exclamation-triangle-fill me-2"></i>
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <div className="mb-3">
            <label className="form-label small fw-semibold">Username or Email</label>
            <div className="input-group">
              <span className="input-group-text bg-light"><i className="bi bi-person"></i></span>
              <input
                type="text"
                className="form-control"
                placeholder="Enter username or email"
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                required
              />
            </div>
          </div>

          <div className="mb-4">
            <div className="d-flex justify-content-between align-items-center">
              <label className="form-label small fw-semibold mb-0">Password</label>
            </div>
            <div className="input-group mt-1">
              <span className="input-group-text bg-light"><i className="bi bi-lock"></i></span>
              <input
                type="password"
                className="form-control"
                placeholder="Enter password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>
          </div>

          <button
            type="submit"
            className="btn btn-enterprise-primary w-100 py-2 mb-3"
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="spinner-border spinner-border-sm me-2" role="status"></span>
                Signing in...
              </>
            ) : (
              'Sign In to Workspace'
            )}
          </button>

          <div className="p-2 bg-light border rounded text-center mb-3">
            <small className="text-muted" style={{ fontSize: '11px' }}>
              💡 Pre-filled with Demo Superuser: <b>shanthi</b> / <b>Reddaiah@3059</b>
            </small>
          </div>

          <div className="text-center small text-muted">
            Don't have an account?{' '}
            <NavLink to="/register" className="text-primary fw-semibold text-decoration-none">
              Create an account
            </NavLink>
          </div>
        </form>
      </div>
    </div>
  );
};

export default LoginPage;
