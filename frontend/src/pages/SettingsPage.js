import React, { useState, useEffect } from 'react';
import api from '../api/client';
import { useAuth } from '../context/AuthContext';
import LoadingSpinner from '../components/LoadingSpinner';

const SettingsPage = () => {
  const { user, refreshUser } = useAuth();
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  // Form states
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [email, setEmail] = useState('');
  const [jobTitle, setJobTitle] = useState('');
  const [targetIndustry, setTargetIndustry] = useState('');
  const [preferredTone, setPreferredTone] = useState('');
  const [customKey, setCustomKey] = useState('');

  const fetchProfile = async () => {
    try {
      const res = await api.get('/api/settings/profile/');
      const data = res.data;
      setProfile(data);
      setFirstName(data.user?.first_name || '');
      setLastName(data.user?.last_name || '');
      setEmail(data.user?.email || '');
      setJobTitle(data.job_title || 'Sales Development Representative');
      setTargetIndustry(data.target_industry || 'Software & SaaS');
      setPreferredTone(data.preferred_tone || 'Professional & Consultative');
    } catch (err) {
      console.error(err);
      setError('Could not load user profile settings.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProfile();
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setSaving(true);

    try {
      const payload = {
        first_name: firstName,
        last_name: lastName,
        email: email,
        job_title: jobTitle,
        target_industry: targetIndustry,
        preferred_tone: preferredTone,
      };

      if (customKey.trim()) {
        payload.custom_openai_key = customKey.trim();
      }

      const res = await api.put('/api/settings/profile/', payload);
      setSuccess('Profile & preferences updated successfully.');
      setProfile(res.data);
      setCustomKey('');
      refreshUser();
    } catch (err) {
      console.error(err);
      setError('Failed to update settings.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <LoadingSpinner message="Loading account settings..." />;

  return (
    <div>
      {/* Header */}
      <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-4">
        <div>
          <h4 className="fw-bold mb-1">Enterprise Settings & Workspace Configuration</h4>
          <p className="text-muted small mb-0">
            Manage your user profile, role permissions, SDR persona tone, and optional OpenAI API key overrides.
          </p>
        </div>
      </div>

      {error && <div className="alert alert-danger py-2 mb-3"><i className="bi bi-exclamation-circle me-2"></i>{error}</div>}
      {success && <div className="alert alert-success py-2 mb-3"><i className="bi bi-check-circle me-2"></i>{success}</div>}

      <div className="row g-4">
        {/* Left Column: Profile Form */}
        <div className="col-12 col-lg-8">
          <div className="enterprise-card">
            <h6 className="card-title-clean mb-3">
              <i className="bi bi-person-lines-fill text-primary"></i> SDR User Profile & Persona Defaults
            </h6>

            <form onSubmit={handleSave}>
              <div className="row g-3 mb-3">
                <div className="col-sm-6">
                  <label className="form-label small fw-semibold">First Name</label>
                  <input
                    type="text"
                    className="form-control form-control-sm"
                    value={firstName}
                    onChange={(e) => setFirstName(e.target.value)}
                  />
                </div>
                <div className="col-sm-6">
                  <label className="form-label small fw-semibold">Last Name</label>
                  <input
                    type="text"
                    className="form-control form-control-sm"
                    value={lastName}
                    onChange={(e) => setLastName(e.target.value)}
                  />
                </div>
              </div>

              <div className="row g-3 mb-3">
                <div className="col-sm-6">
                  <label className="form-label small fw-semibold">Username</label>
                  <input
                    type="text"
                    className="form-control form-control-sm bg-light"
                    value={user?.username || ''}
                    disabled
                  />
                  <small className="text-muted" style={{ fontSize: '11px' }}>Username cannot be changed.</small>
                </div>
                <div className="col-sm-6">
                  <label className="form-label small fw-semibold">Email Address</label>
                  <input
                    type="email"
                    className="form-control form-control-sm"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                  />
                </div>
              </div>

              <div className="row g-3 mb-3">
                <div className="col-sm-6">
                  <label className="form-label small fw-semibold">Your Job Title / Persona</label>
                  <input
                    type="text"
                    className="form-control form-control-sm"
                    value={jobTitle}
                    onChange={(e) => setJobTitle(e.target.value)}
                    placeholder="e.g. Senior Enterprise SDR"
                  />
                </div>
                <div className="col-sm-6">
                  <label className="form-label small fw-semibold">Target Industry Vertical</label>
                  <input
                    type="text"
                    className="form-control form-control-sm"
                    value={targetIndustry}
                    onChange={(e) => setTargetIndustry(e.target.value)}
                    placeholder="e.g. B2B Enterprise SaaS"
                  />
                </div>
              </div>

              <div className="mb-4">
                <label className="form-label small fw-semibold">Default Outreach Tone</label>
                <select
                  className="form-select form-select-sm"
                  value={preferredTone}
                  onChange={(e) => setPreferredTone(e.target.value)}
                >
                  <option value="Professional & Consultative">Professional & Consultative (Enterprise Standard)</option>
                  <option value="Bold & Direct">Bold & Direct (High Energy)</option>
                  <option value="Friendly & Relatable">Friendly & Relatable (Conversational)</option>
                  <option value="Technical & Data-Driven">Technical & Data-Driven (Engineering / Product)</option>
                </select>
              </div>

              {/* Custom OpenAI Key Override */}
              <div className="p-3 bg-light border rounded mb-4">
                <h6 className="fw-bold text-dark small mb-1">
                  <i className="bi bi-key-fill text-warning me-1"></i> Custom OpenAI API Key (Optional User Override)
                </h6>
                <p className="text-muted small mb-3" style={{ fontSize: '12px' }}>
                  By default, the application uses the system <code>OPENAI_API_KEY</code> from the backend <code>.env</code> file.
                  You may optionally supply your personal key here. Your key is stored securely in MySQL and never transmitted to client code.
                </p>

                {profile?.custom_openai_key_configured && (
                  <div className="mb-2">
                    <span className="badge bg-success-subtle text-success border border-success small me-2">
                      <i className="bi bi-check-circle me-1"></i> Custom Key Active
                    </span>
                    <span className="text-muted small">Masked: <code>{profile.custom_openai_key_masked}</code></span>
                  </div>
                )}

                <div className="input-group input-group-sm">
                  <span className="input-group-text bg-white"><i className="bi bi-shield-lock"></i></span>
                  <input
                    type="password"
                    className="form-control"
                    placeholder="Enter sk-... to override (or leave blank to keep current)"
                    value={customKey}
                    onChange={(e) => setCustomKey(e.target.value)}
                  />
                </div>
              </div>

              <button type="submit" className="btn btn-enterprise-primary" disabled={saving}>
                {saving ? (
                  <>
                    <span className="spinner-border spinner-border-sm me-2" role="status"></span>
                    Saving Preferences...
                  </>
                ) : (
                  <>
                    <i className="bi bi-check2-circle me-1"></i> Save Changes
                  </>
                )}
              </button>
            </form>
          </div>
        </div>

        {/* Right Column: System Telemetry Card */}
        <div className="col-12 col-lg-4">
          <div className="enterprise-card mb-4">
            <h6 className="card-title-clean mb-3">
              <i className="bi bi-hdd-network text-success"></i> Architecture & Stack Telemetry
            </h6>

            <ul className="list-group list-group-flush small">
              <li className="list-group-item px-0 d-flex justify-content-between align-items-center">
                <span className="text-muted">Backend Framework</span>
                <span className="fw-semibold text-dark">Django 5.2 & DRF</span>
              </li>
              <li className="list-group-item px-0 d-flex justify-content-between align-items-center">
                <span className="text-muted">Primary Database</span>
                <span className="fw-semibold text-dark">MySQL 8.0</span>
              </li>
              <li className="list-group-item px-0 d-flex justify-content-between align-items-center">
                <span className="text-muted">Vector Store</span>
                <span className="fw-semibold text-dark">ChromaDB Persistent</span>
              </li>
              <li className="list-group-item px-0 d-flex justify-content-between align-items-center">
                <span className="text-muted">AI Embeddings</span>
                <span className="fw-semibold text-dark">OpenAI 1536-dim</span>
              </li>
              <li className="list-group-item px-0 d-flex justify-content-between align-items-center">
                <span className="text-muted">Document Processing</span>
                <span className="fw-semibold text-dark">PyMuPDF / docx / openpyxl</span>
              </li>
              <li className="list-group-item px-0 d-flex justify-content-between align-items-center">
                <span className="text-muted">Frontend UI</span>
                <span className="fw-semibold text-dark">React 18 + Bootstrap 5</span>
              </li>
              <li className="list-group-item px-0 d-flex justify-content-between align-items-center">
                <span className="text-muted">PDF Engine</span>
                <span className="fw-semibold text-dark">ReportLab 5.1</span>
              </li>
            </ul>
          </div>

          <div className="enterprise-card">
            <h6 className="card-title-clean mb-2">
              <i className="bi bi-shield-check text-primary"></i> Security & Document Privacy
            </h6>
            <p className="text-muted small mb-2" style={{ lineHeight: '1.5' }}>
              Documents and vector embeddings are partitioned per user ID. Cross-user data leakage is strictly blocked at the database and vector levels.
            </p>
            <div className="d-flex align-items-center gap-2">
              <span className="badge bg-success-subtle text-success small rounded-pill">
                <i className="bi bi-lock-fill me-1"></i> RBAC Enforced
              </span>
              <span className="badge bg-primary-subtle text-primary small rounded-pill">
                Isolated Vectors
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SettingsPage;
