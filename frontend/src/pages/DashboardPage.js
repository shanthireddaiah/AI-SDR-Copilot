import React, { useState, useEffect } from 'react';
import { NavLink } from 'react-router-dom';
import api from '../api/client';
import LoadingSpinner from '../components/LoadingSpinner';

const DashboardPage = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const res = await api.get('/api/dashboard/stats/');
        setData(res.data);
      } catch (err) {
        console.error(err);
        setError('Failed to load live dashboard statistics.');
      } finally {
        setLoading(false);
      }
    };

    fetchDashboard();
  }, []);

  if (loading) return <LoadingSpinner message="Loading enterprise telemetry..." />;

  const { metrics, system_status, recent_documents, recent_companies, activities } = data || {};

  return (
    <div>
      {/* Page Title & Status Banner */}
      <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-4">
        <div>
          <h4 className="fw-bold mb-1">Executive Sales & Research Command Center</h4>
          <p className="text-muted small mb-0">
            Real-time telemetry, RAG knowledge base statistics, and target account intelligence.
          </p>
        </div>
        <div className="d-flex align-items-center gap-2">
          <span className={`badge ${system_status?.demo_mode ? 'bg-warning-subtle text-warning-emphasis border border-warning' : 'bg-success-subtle text-success-emphasis border border-success'} px-3 py-2 rounded-pill small`}>
            <i className={`bi ${system_status?.demo_mode ? 'bi-lightning-charge' : 'bi-check-circle-fill'} me-1`}></i>
            {system_status?.ai_provider || 'OpenAI Connected'}
          </span>
          <span className="badge bg-primary-subtle text-primary border border-primary px-3 py-2 rounded-pill small">
            <i className="bi bi-database-fill-gear me-1"></i>
            {system_status?.database_engine || 'MySQL 8.0'}
          </span>
        </div>
      </div>

      {error && <div className="alert alert-danger py-2">{error}</div>}

      {/* Metric Cards Row */}
      <div className="row g-3 mb-4">
        <div className="col-12 col-sm-6 col-xl-3">
          <div className="metric-card">
            <div className="metric-icon-box bg-primary-subtle text-primary">
              <i className="bi bi-file-earmark-pdf-fill"></i>
            </div>
            <div>
              <div className="metric-number">{metrics?.total_documents ?? 0}</div>
              <div className="metric-label">Uploaded Documents</div>
              <small className="text-success fw-semibold" style={{ fontSize: '11px' }}>
                {metrics?.indexed_documents ?? 0} Indexed in ChromaDB
              </small>
            </div>
          </div>
        </div>

        <div className="col-12 col-sm-6 col-xl-3">
          <div className="metric-card">
            <div className="metric-icon-box bg-success-subtle text-success">
              <i className="bi bi-buildings-fill"></i>
            </div>
            <div>
              <div className="metric-number">{metrics?.total_companies ?? 0}</div>
              <div className="metric-label">Researched Accounts</div>
              <small className="text-muted" style={{ fontSize: '11px' }}>
                Multi-source intelligence
              </small>
            </div>
          </div>
        </div>

        <div className="col-12 col-sm-6 col-xl-3">
          <div className="metric-card">
            <div className="metric-icon-box bg-info-subtle text-info">
              <i className="bi bi-chat-square-quote-fill"></i>
            </div>
            <div>
              <div className="metric-number">{metrics?.total_conversations ?? 0}</div>
              <div className="metric-label">RAG Chat Sessions</div>
              <small className="text-primary fw-semibold" style={{ fontSize: '11px' }}>
                {metrics?.vector_chunks_stored ?? 0} Vector Chunks
              </small>
            </div>
          </div>
        </div>

        <div className="col-12 col-sm-6 col-xl-3">
          <div className="metric-card">
            <div className="metric-icon-box bg-purple-subtle text-purple" style={{ backgroundColor: '#f3e8ff', color: '#7e22ce' }}>
              <i className="bi bi-send-check-fill"></i>
            </div>
            <div>
              <div className="metric-number">{metrics?.total_outreach ?? 0}</div>
              <div className="metric-label">Outreach Campaigns</div>
              <small className="text-muted" style={{ fontSize: '11px' }}>
                Cold Email & LinkedIn
              </small>
            </div>
          </div>
        </div>
      </div>

      {/* Quick Action Bar */}
      <div className="enterprise-card p-3 mb-4">
        <div className="d-flex flex-wrap align-items-center justify-content-between gap-2">
          <div className="d-flex align-items-center gap-2">
            <i className="bi bi-lightning-fill text-warning fs-5"></i>
            <span className="fw-bold small">Enterprise Quick Actions:</span>
          </div>
          <div className="d-flex flex-wrap gap-2">
            <NavLink to="/documents" className="btn btn-enterprise-primary">
              <i className="bi bi-upload"></i> Upload & Index Document
            </NavLink>
            <NavLink to="/research" className="btn btn-enterprise-secondary">
              <i className="bi bi-search"></i> Research Target Company
            </NavLink>
            <NavLink to="/chat" className="btn btn-enterprise-secondary">
              <i className="bi bi-chat-dots"></i> Launch Copilot Chat
            </NavLink>
            <NavLink to="/outreach" className="btn btn-enterprise-secondary">
              <i className="bi bi-envelope-plus"></i> Generate Outreach
            </NavLink>
          </div>
        </div>
      </div>

      {/* Tables & Activity Row */}
      <div className="row g-4">
        {/* Left: Recent Companies */}
        <div className="col-12 col-lg-7">
          <div className="enterprise-card h-100">
            <div className="card-header-clean">
              <h6 className="card-title-clean">
                <i className="bi bi-building-check text-primary"></i>
                Recent Account Intelligence
              </h6>
              <NavLink to="/research" className="small text-primary text-decoration-none fw-semibold">
                View All <i className="bi bi-arrow-right"></i>
              </NavLink>
            </div>

            {recent_companies && recent_companies.length > 0 ? (
              <div className="table-responsive">
                <table className="enterprise-table">
                  <thead>
                    <tr>
                      <th>Account</th>
                      <th>Industry</th>
                      <th>Created</th>
                      <th className="text-end">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {recent_companies.map((comp) => (
                      <tr key={comp.id}>
                        <td>
                          <div className="fw-semibold text-primary">{comp.name}</div>
                          {comp.website && (
                            <a href={comp.website.startsWith('http') ? comp.website : `https://${comp.website}`} target="_blank" rel="noreferrer" className="text-muted small text-decoration-none">
                              <i className="bi bi-link-45deg"></i> {comp.website.replace(/^https?:\/\//, '')}
                            </a>
                          )}
                        </td>
                        <td>
                          <span className="badge bg-light text-secondary border">
                            {comp.industry || 'Technology'}
                          </span>
                        </td>
                        <td className="text-muted small">
                          {new Date(comp.created_at).toLocaleDateString()}
                        </td>
                        <td className="text-end">
                          <NavLink to={`/research?id=${comp.id}`} className="btn btn-sm btn-outline-primary py-1 px-2" title="View Intelligence Profile">
                            <i className="bi bi-eye"></i> View
                          </NavLink>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="text-center py-4 text-muted small">
                <i className="bi bi-inbox fs-2 d-block text-muted mb-2"></i>
                No company profiles yet. Click "Research Target Company" to start!
              </div>
            )}
          </div>
        </div>

        {/* Right: Activity Feed */}
        <div className="col-12 col-lg-5">
          <div className="enterprise-card h-100">
            <div className="card-header-clean">
              <h6 className="card-title-clean">
                <i className="bi bi-activity text-success"></i>
                Live Activity Audit
              </h6>
              <span className="badge bg-success-subtle text-success small rounded-pill">Active</span>
            </div>

            {activities && activities.length > 0 ? (
              <div className="d-flex flex-column gap-3">
                {activities.map((act) => (
                  <div key={act.id} className="d-flex align-items-start gap-3 p-2 rounded hover-subtle">
                    <div
                      className={`rounded-circle d-flex align-items-center justify-content-center p-2 ${
                        act.type === 'document' ? 'bg-primary-subtle text-primary' :
                        act.type === 'company' ? 'bg-success-subtle text-success' : 'bg-warning-subtle text-warning'
                      }`}
                      style={{ width: '36px', height: '36px', flexShrink: 0 }}
                    >
                      <i className={`bi ${act.type === 'document' ? 'bi-file-earmark-check' : act.type === 'company' ? 'bi-building' : 'bi-send'}`}></i>
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="small fw-semibold text-truncate">{act.action}</div>
                      <div className="text-muted" style={{ fontSize: '11px' }}>
                        {new Date(act.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} • {new Date(act.timestamp).toLocaleDateString()}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-4 text-muted small">
                <i className="bi bi-clock-history fs-2 d-block text-muted mb-2"></i>
                No recent activity logged yet.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
