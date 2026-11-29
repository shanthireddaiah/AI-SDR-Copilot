import React, { useState, useEffect } from 'react';
import { useSearchParams, NavLink } from 'react-router-dom';
import api from '../api/client';
import LoadingSpinner from '../components/LoadingSpinner';

const CompanyResearchPage = () => {
  const [searchParams] = useSearchParams();
  const [companies, setCompanies] = useState([]);
  const [selectedCompany, setSelectedCompany] = useState(null);
  const [loading, setLoading] = useState(true);
  const [researching, setResearching] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  // Form states
  const [name, setName] = useState('');
  const [website, setWebsite] = useState('');
  const [industry, setIndustry] = useState('');
  const [description, setDescription] = useState('');

  const fetchCompanies = async (selectId = null) => {
    try {
      const res = await api.get('/api/research/companies/');
      const list = res.data.companies || [];
      setCompanies(list);

      const targetId = selectId || searchParams.get('id');
      if (targetId) {
        const found = list.find((c) => String(c.id) === String(targetId));
        if (found) setSelectedCompany(found);
      } else if (list.length > 0 && !selectedCompany) {
        setSelectedCompany(list[0]);
      }
    } catch (err) {
      console.error(err);
      setError('Could not load company research profiles.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCompanies();
  }, [searchParams]);

  const handleStartResearch = async (e) => {
    e.preventDefault();
    if (!name.trim()) {
      setError('Please enter a company name.');
      return;
    }

    setError('');
    setSuccess('');
    setResearching(true);

    try {
      const res = await api.post('/api/research/companies/', {
        name: name.trim(),
        website: website.trim(),
        industry: industry.trim(),
        user_description: description.trim(),
      });

      setSuccess(`Intelligence profile generated successfully for '${name}'!`);
      setName('');
      setWebsite('');
      setIndustry('');
      setDescription('');

      await fetchCompanies(res.data.id);
      setSelectedCompany(res.data);
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.error || 'Company research generation failed.');
    } finally {
      setResearching(false);
    }
  };

  const handleDelete = async (comp) => {
    if (!window.confirm(`Delete research profile for '${comp.name}'?`)) return;

    try {
      await api.delete(`/api/research/companies/${comp.id}/`);
      setSuccess(`Profile for '${comp.name}' deleted.`);
      const updated = companies.filter((c) => c.id !== comp.id);
      setCompanies(updated);
      if (selectedCompany?.id === comp.id) {
        setSelectedCompany(updated.length > 0 ? updated[0] : null);
      }
    } catch (err) {
      console.error(err);
      setError('Failed to delete company profile.');
    }
  };

  const handleExportPDF = (companyId, companyName) => {
    const token = localStorage.getItem('token');
    const url = `/api/research/companies/${companyId}/export-pdf/`;
    
    // Trigger direct download with auth
    api.get(url, { responseType: 'blob' })
      .then((response) => {
        const blob = new Blob([response.data], { type: 'application/pdf' });
        const downloadUrl = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = downloadUrl;
        link.download = `${companyName.toLowerCase().replace(/\s+/g, '_')}_intelligence_report.pdf`;
        document.body.appendChild(link);
        link.click();
        link.remove();
      })
      .catch((err) => {
        console.error(err);
        setError('Failed to generate PDF report.');
      });
  };

  return (
    <div>
      {/* Title */}
      <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-4">
        <div>
          <h4 className="fw-bold mb-1">Company Research & Target Account Intelligence</h4>
          <p className="text-muted small mb-0">
            Generate 8-dimension multi-source intelligence combining live public web data and internal RAG document collaterals.
          </p>
        </div>
      </div>

      {error && <div className="alert alert-danger py-2 mb-3"><i className="bi bi-exclamation-circle me-2"></i>{error}</div>}
      {success && <div className="alert alert-success py-2 mb-3"><i className="bi bi-check-circle me-2"></i>{success}</div>}

      <div className="row g-4">
        {/* Left Column: Research Form & Previous Companies */}
        <div className="col-12 col-lg-4">
          {/* Research Input Form */}
          <div className="enterprise-card mb-4">
            <h6 className="card-title-clean mb-3">
              <i className="bi bi-search text-primary"></i> Research New Account
            </h6>
            <form onSubmit={handleStartResearch}>
              <div className="mb-3">
                <label className="form-label small fw-semibold">Target Company Name *</label>
                <input
                  type="text"
                  className="form-control form-control-sm"
                  placeholder="e.g. Acme Corporation, Stripe, Datadog"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  disabled={researching}
                  required
                />
              </div>

              <div className="mb-3">
                <label className="form-label small fw-semibold">Website URL (Optional)</label>
                <div className="input-group input-group-sm">
                  <span className="input-group-text bg-light"><i className="bi bi-globe"></i></span>
                  <input
                    type="text"
                    className="form-control"
                    placeholder="e.g. stripe.com or https://..."
                    value={website}
                    onChange={(e) => setWebsite(e.target.value)}
                    disabled={researching}
                  />
                </div>
                <small className="text-muted" style={{ fontSize: '11px' }}>Enables real-time public web content extraction.</small>
              </div>

              <div className="mb-3">
                <label className="form-label small fw-semibold">Industry Category</label>
                <input
                  type="text"
                  className="form-control form-control-sm"
                  placeholder="e.g. Enterprise Fintech, Cyber Security, Healthcare"
                  value={industry}
                  onChange={(e) => setIndustry(e.target.value)}
                  disabled={researching}
                />
              </div>

              <div className="mb-3">
                <label className="form-label small fw-semibold">Initial Context / Notes</label>
                <textarea
                  className="form-control form-control-sm"
                  rows="2"
                  placeholder="e.g. Scaling their EMEA sales team; evaluating modern compliance tools."
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  disabled={researching}
                ></textarea>
              </div>

              <button
                type="submit"
                className="btn btn-enterprise-primary w-100"
                disabled={researching || !name.trim()}
              >
                {researching ? (
                  <>
                    <span className="spinner-border spinner-border-sm me-2" role="status"></span>
                    Synthesizing Multi-Source Intelligence...
                  </>
                ) : (
                  <>
                    <i className="bi bi-cpu-fill me-1"></i> Generate Company Research
                  </>
                )}
              </button>
            </form>
          </div>

          {/* Researched Accounts List */}
          <div className="enterprise-card">
            <h6 className="card-title-clean mb-3">
              <i className="bi bi-archive text-secondary"></i> Researched Accounts ({companies.length})
            </h6>

            {loading ? (
              <LoadingSpinner message="Loading accounts..." />
            ) : companies.length > 0 ? (
              <div className="d-flex flex-column gap-2" style={{ maxHeight: '380px', overflowY: 'auto' }}>
                {companies.map((comp) => (
                  <div
                    key={comp.id}
                    className={`p-2 rounded border cursor-pointer d-flex align-items-center justify-content-between ${
                      selectedCompany?.id === comp.id ? 'bg-primary-subtle border-primary text-primary fw-semibold' : 'bg-light hover-subtle'
                    }`}
                    onClick={() => setSelectedCompany(comp)}
                    style={{ fontSize: '13px' }}
                  >
                    <div className="text-truncate flex-1">
                      <div className="text-truncate">{comp.name}</div>
                      <small className="text-muted" style={{ fontSize: '11px' }}>{comp.industry || 'General'}</small>
                    </div>
                    <button
                      className="btn btn-link text-muted p-0 ms-2"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDelete(comp);
                      }}
                      title="Delete profile"
                    >
                      <i className="bi bi-trash"></i>
                    </button>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-4 text-muted small">
                No target accounts researched yet.
              </div>
            )}
          </div>
        </div>

        {/* Right Column: 8-Dimension Intelligence Dossier */}
        <div className="col-12 col-lg-8">
          {selectedCompany ? (
            <div className="enterprise-card">
              {/* Header with Title and Action Buttons */}
              <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 pb-3 mb-4 border-bottom">
                <div>
                  <div className="d-flex align-items-center gap-2">
                    <h4 className="fw-bold mb-0 text-primary">{selectedCompany.name}</h4>
                    <span className="badge bg-primary-subtle text-primary border border-primary-subtle">
                      {selectedCompany.industry || 'Enterprise'}
                    </span>
                  </div>
                  {selectedCompany.website && (
                    <a
                      href={selectedCompany.website.startsWith('http') ? selectedCompany.website : `https://${selectedCompany.website}`}
                      target="_blank"
                      rel="noreferrer"
                      className="text-muted small text-decoration-none"
                    >
                      <i className="bi bi-link-45deg"></i> {selectedCompany.website}
                    </a>
                  )}
                </div>

                <div className="d-flex flex-wrap gap-2">
                  <button
                    className="btn btn-enterprise-secondary btn-sm"
                    onClick={() => handleExportPDF(selectedCompany.id, selectedCompany.name)}
                    title="Download Executive PDF Dossier"
                  >
                    <i className="bi bi-file-earmark-pdf-fill text-danger me-1"></i> Export PDF Report
                  </button>
                  <NavLink
                    to={`/chat?company_id=${selectedCompany.id}`}
                    className="btn btn-enterprise-primary btn-sm"
                  >
                    <i className="bi bi-chat-dots-fill me-1"></i> Copilot Chat
                  </NavLink>
                  <NavLink
                    to={`/outreach?company_id=${selectedCompany.id}`}
                    className="btn btn-enterprise-secondary btn-sm"
                  >
                    <i className="bi bi-send-fill me-1"></i> Generate Outreach
                  </NavLink>
                </div>
              </div>

              {/* 8 Enterprise Research Dimensions */}
              <div className="row g-3">
                {/* 1. Overview */}
                <div className="col-12">
                  <div className="p-3 bg-light rounded border">
                    <h6 className="fw-bold text-primary mb-2">
                      <i className="bi bi-info-circle-fill me-2"></i>1. Executive Business Overview
                    </h6>
                    <p className="small mb-0" style={{ lineHeight: '1.6', whiteSpace: 'pre-line' }}>
                      {selectedCompany.overview || 'Overview unavailable.'}
                    </p>
                  </div>
                </div>

                {/* 2. Products and Services */}
                <div className="col-12 col-md-6">
                  <div className="p-3 bg-light rounded border h-100">
                    <h6 className="fw-bold text-primary mb-2">
                      <i className="bi bi-box-seam-fill me-2"></i>2. Products & Platform Offerings
                    </h6>
                    <div className="small" style={{ lineHeight: '1.6', whiteSpace: 'pre-line' }}>
                      {selectedCompany.products || 'Products information unavailable.'}
                    </div>
                  </div>
                </div>

                {/* 3. Business Model */}
                <div className="col-12 col-md-6">
                  <div className="p-3 bg-light rounded border h-100">
                    <h6 className="fw-bold text-primary mb-2">
                      <i className="bi bi-cash-stack me-2"></i>3. Business Model & Revenue Streams
                    </h6>
                    <div className="small" style={{ lineHeight: '1.6', whiteSpace: 'pre-line' }}>
                      {selectedCompany.business_model || 'B2B enterprise licensing and recurring subscriptions.'}
                    </div>
                  </div>
                </div>

                {/* 4. Target Customers */}
                <div className="col-12 col-md-6">
                  <div className="p-3 bg-light rounded border h-100">
                    <h6 className="fw-bold text-primary mb-2">
                      <i className="bi bi-people-fill me-2"></i>4. Target Customers & Buyer Personas
                    </h6>
                    <div className="small" style={{ lineHeight: '1.6', whiteSpace: 'pre-line' }}>
                      {selectedCompany.target_customers || 'Mid-market to Fortune 500 decision makers.'}
                    </div>
                  </div>
                </div>

                {/* 5. Competitors */}
                <div className="col-12 col-md-6">
                  <div className="p-3 bg-light rounded border h-100">
                    <h6 className="fw-bold text-primary mb-2">
                      <i className="bi bi-diagram-3-fill me-2"></i>5. Competitor Landscape & Peers
                    </h6>
                    <div className="small" style={{ lineHeight: '1.6', whiteSpace: 'pre-line' }}>
                      {selectedCompany.competitors || 'Direct software and enterprise market peers.'}
                    </div>
                  </div>
                </div>

                {/* 6. Challenges & Pain Points */}
                <div className="col-12 col-md-6">
                  <div className="p-3 bg-light rounded border h-100">
                    <h6 className="fw-bold text-danger mb-2">
                      <i className="bi bi-exclamation-octagon-fill me-2"></i>6. Business Challenges & Friction Points
                    </h6>
                    <div className="small" style={{ lineHeight: '1.6', whiteSpace: 'pre-line' }}>
                      {selectedCompany.challenges || selectedCompany.pain_points || 'Operational overhead and workflow bottlenecks.'}
                    </div>
                  </div>
                </div>

                {/* 7. Sales Opportunities */}
                <div className="col-12 col-md-6">
                  <div className="p-3 bg-light rounded border h-100">
                    <h6 className="fw-bold text-success mb-2">
                      <i className="bi bi-graph-up-arrow me-2"></i>7. Potential Sales Opportunities
                    </h6>
                    <div className="small" style={{ lineHeight: '1.6', whiteSpace: 'pre-line' }}>
                      {selectedCompany.sales_opportunities || 'Lead with intelligent workflow automation and quantified ROI proofs.'}
                    </div>
                  </div>
                </div>

                {/* 8. Discovery Insights */}
                <div className="col-12">
                  <div className="p-3 rounded border" style={{ backgroundColor: '#eff6ff', borderColor: '#bfdbfe' }}>
                    <h6 className="fw-bold text-primary mb-2">
                      <i className="bi bi-lightbulb-fill me-2"></i>8. Actionable Insights for Discovery Calls
                    </h6>
                    <div className="small text-dark" style={{ lineHeight: '1.6', whiteSpace: 'pre-line' }}>
                      {selectedCompany.sales_insights || 'Focus discussions on fast time-to-value and low-friction pilot deployment.'}
                    </div>
                  </div>
                </div>

                {/* Verified Source Attribution */}
                {selectedCompany.sources_used && selectedCompany.sources_used.length > 0 && (
                  <div className="col-12">
                    <div className="p-3 border rounded bg-white">
                      <div className="text-muted small fw-semibold text-uppercase mb-2">
                        <i className="bi bi-check-circle-fill text-success me-1"></i> Verified Evidence & Public Sources Used
                      </div>
                      <div className="row g-2">
                        {selectedCompany.sources_used.map((s, idx) => (
                          <div key={idx} className="col-12 col-md-6">
                            <div className="p-2 border rounded bg-light small">
                              <span className="badge bg-secondary me-2">{s.type || 'Source'}</span>
                              <b className="text-dark">{s.source}</b>
                              {s.snippet && (
                                <p className="text-muted mb-0 mt-1" style={{ fontSize: '11px' }}>
                                  "{s.snippet.slice(0, 110)}..."
                                </p>
                              )}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="enterprise-card text-center py-5">
              <i className="bi bi-buildings fs-1 text-muted d-block mb-3"></i>
              <h5 className="fw-bold">No Account Selected</h5>
              <p className="text-muted small">
                Choose an account from the list or fill out the form on the left to generate new AI research.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default CompanyResearchPage;
