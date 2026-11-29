import React, { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const RegisterPage = () => {
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const { register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (password.length < 6) {
      setError('Password must be at least 6 characters.');
      return;
    }

    setLoading(true);

    try {
      await register({
        username: username.trim(),
        email: email.trim(),
        password: password,
        first_name: firstName.trim(),
        last_name: lastName.trim(),
      });
      navigate('/dashboard');
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.error || 'Registration failed. Please check your details.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="d-flex align-items-center justify-content-center min-vh-100 bg-page p-3">
      <div className="enterprise-card p-4 p-md-5" style={{ width: '100%', maxWidth: '480px' }}>
        <div className="text-center mb-4">
          <div className="brand-icon mx-auto mb-3" style={{ width: '48px', height: '48px', fontSize: '24px' }}>
            <i className="bi bi-cpu-fill"></i>
          </div>
          <h4 className="fw-bold mb-1">Create an SDR Workspace</h4>
          <p className="text-muted small">Register for enterprise AI company research & document intelligence</p>
        </div>

        {error && (
          <div className="alert alert-danger py-2 small mb-3">
            <i className="bi bi-exclamation-triangle-fill me-2"></i>
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <div className="row g-2 mb-3">
            <div className="col-6">
              <label className="form-label small fw-semibold">First Name</label>
              <input
                type="text"
                className="form-control form-control-sm"
                placeholder="John"
                value={firstName}
                onChange={(e) => setFirstName(e.target.value)}
              />
            </div>
            <div className="col-6">
              <label className="form-label small fw-semibold">Last Name</label>
              <input
                type="text"
                className="form-control form-control-sm"
                placeholder="Doe"
                value={lastName}
                onChange={(e) => setLastName(e.target.value)}
              />
            </div>
          </div>

          <div className="mb-3">
            <label className="form-label small fw-semibold">Username *</label>
            <input
              type="text"
              className="form-control form-control-sm"
              placeholder="johndoe"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>

          <div className="mb-3">
            <label className="form-label small fw-semibold">Work Email Address</label>
            <input
              type="email"
              className="form-control form-control-sm"
              placeholder="john.doe@company.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>

          <div className="mb-4">
            <label className="form-label small fw-semibold">Password *</label>
            <input
              type="password"
              className="form-control form-control-sm"
              placeholder="Min. 6 characters"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button
            type="submit"
            className="btn btn-enterprise-primary w-100 py-2 mb-3"
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="spinner-border spinner-border-sm me-2" role="status"></span>
                Creating account...
              </>
            ) : (
              'Create Workspace Account'
            )}
          </button>

          <div className="text-center small text-muted">
            Already have an account?{' '}
            <NavLink to="/login" className="text-primary fw-semibold text-decoration-none">
              Sign In
            </NavLink>
          </div>
        </form>
      </div>
    </div>
  );
};

export default RegisterPage;
