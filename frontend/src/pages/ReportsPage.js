import React, { useState, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import api from '../api/client';
import LoadingSpinner from '../components/LoadingSpinner';

const ReportsPage = () => {
  const [reports, setReports] = useState([]);
  const [companies, setCompanies] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [selectedReport, setSelectedReport] = useState(null);

  // Form states
  const [reportType, setReportType] = useState('company_research');
  const [selectedCompanyId, setSelectedCompanyId] = useState('');
  const [selectedDocId, setSelectedDocId] = useState('');
  const [customTitle, setCustomTitle] = useState('');
  const [showModal, setShowModal] = useState(false);

  const fetchReports = async () => {
    try {
      const res = await api.get('/api/reports/');
      setReports(res.data.reports || []);
    } catch (err) {
      console.error(err);
      setError('Could not load reports.');
    } finally {
      setLoading(false);
    }
  };

  const fetchMetadata = async () => {
    try {
      const [compRes, docRes] = await Promise.all([
        api.get('/api/research/companies/'),
        api.get('/api/documents/'),
      ]);
      setCompanies(compRes.data.companies || []);
      setDocuments(docRes.data.documents || []);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchReports();
    fetchMetadata();
  }, []);

  const handleGenerateReport = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setGenerating(true);

    const payload = {
      report_type: reportType,
      title: customTitle.trim() || undefined,
    };

    if (reportType === 'company_research') {
      if (!selectedCompanyId) {
        setError('Please select a target company.');
        setGenerating(false);
        return;
      }
      payload.company_id = selectedCompanyId;
    } else {
      if (!selectedDocId) {
        setError('Please select a document to summarize.');
        setGenerating(false);
        return;
      }
      payload.document_id = selectedDocId;
    }

    try {
      const res = await api.post('/api/reports/', payload);
      setSuccess('Research Report generated successfully!');
      setShowModal(false);
      setCustomTitle('');
      setReports([res.data, ...reports]);
      setSelectedReport(res.data);
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.error || 'Failed to generate report.');
    } finally {
      setGenerating(false);
    }
  };

  const handleDownloadPDF = (reportId, title) => {
    api.get(`/api/reports/${reportId}/download/`, { responseType: 'blob' })
      .then((response) => {
        const blob = new Blob([response.data], { type: 'application/pdf' });
        const downloadUrl = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = downloadUrl;
        link.download = `${title.toLowerCase().replace(/\s+/g, '_').slice(0, 30)}.pdf`;
        document.body.appendChild(link);
        link.click();
        link.remove();
      })
      .catch((err) => {
        console.error(err);
        setError('Failed to download PDF report.');
      });
  };

  const handleDeleteReport = async (reportId) => {
    if (!window.confirm('Delete this research report?')) return;
    try {
      await api.delete(`/api/reports/${reportId}/`);
      setReports(reports.filter((r) => r.id !== reportId));
      if (selectedReport?.id === reportId) setSelectedReport(null);
    } catch (err) {
      console.error(err);
      setError('Failed to delete report.');
    }
  };

  return (
    <div>
      {/* Header */}
      <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-4">
        <div>
          <h4 className="fw-bold mb-1">Executive Research Reports & Document Summaries</h4>
          <p className="text-muted small mb-0">
            Generate, read, and export comprehensive multi-page executive dossiers in PDF format.
          </p>
        </div>
        <button
          className="btn btn-enterprise-primary"
          onClick={() => setShowModal(true)}
        >
          <i className="bi bi-file-earmark-plus-fill me-1"></i> Generate New Report
        </button>
      </div>

      {error && <div className="alert alert-danger py-2 mb-3"><i className="bi bi-exclamation-circle me-2"></i>{error}</div>}
      {success && <div className="alert alert-success py-2 mb-3"><i className="bi bi-check-circle me-2"></i>{success}</div>}

      {/* Reports Table */}
      <div className="enterprise-card p-0 overflow-hidden mb-4">
        {loading ? (
          <LoadingSpinner message="Loading reports..." />
        ) : reports.length > 0 ? (
          <div className="table-responsive">
            <table className="enterprise-table">
              <thead>
                <tr>
                  <th>Report Title</th>
                  <th>Category</th>
                  <th>Subject Account / Document</th>
                  <th>Generated Date</th>
                  <th className="text-end">Actions</th>
                </tr>
              </thead>
              <tbody>
                {reports.map((rep) => (
                  <tr key={rep.id}>
                    <td>
                      <div className="d-flex align-items-center gap-2">
                        <i className="bi bi-file-earmark-pdf-fill text-danger fs-5"></i>
                        <div>
                          <div className="fw-semibold text-primary">{rep.title}</div>
                          <small className="text-muted" style={{ fontSize: '11px' }}>
                            {rep.executive_summary?.slice(0, 60)}...
                          </small>
                        </div>
                      </div>
                    </td>
                    <td>
                      <span className={`badge ${rep.report_type === 'company_research' ? 'bg-primary-subtle text-primary border border-primary-subtle' : 'bg-success-subtle text-success border border-success-subtle'}`}>
                        {rep.report_type === 'company_research' ? 'Company Dossier' : 'Document Summary'}
                      </span>
                    </td>
                    <td className="small">
                      {rep.company_name ? (
                        <span className="text-dark fw-semibold"><i className="bi bi-building me-1"></i>{rep.company_name}</span>
                      ) : (
                        <span className="text-muted"><i className="bi bi-file-earmark-text me-1"></i>{rep.document_title || 'Document'}</span>
                      )}
                    </td>
                    <td className="small text-muted">
                      {new Date(rep.created_at).toLocaleDateString()}
                    </td>
                    <td className="text-end">
                      <div className="btn-group btn-group-sm">
                        <button
                          className="btn btn-outline-secondary"
                          title="View In-App"
                          onClick={() => setSelectedReport(rep)}
                        >
                          <i className="bi bi-eye"></i> View
                        </button>
                        <button
                          className="btn btn-outline-primary"
                          title="Download PDF"
                          onClick={() => handleDownloadPDF(rep.id, rep.title)}
                        >
                          <i className="bi bi-download"></i> PDF
                        </button>
                        <button
                          className="btn btn-outline-danger"
                          title="Delete Report"
                          onClick={() => handleDeleteReport(rep.id)}
                        >
                          <i className="bi bi-trash"></i>
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-5">
            <i className="bi bi-file-earmark-text fs-1 text-muted d-block mb-3"></i>
            <h6 className="fw-bold">No research reports generated yet</h6>
            <p className="text-muted small mb-3">
              Synthesize company dossiers or multi-page document summaries with verified citations.
            </p>
            <button
              className="btn btn-enterprise-primary btn-sm"
              onClick={() => setShowModal(true)}
            >
              Generate First Report
            </button>
          </div>
        )}
      </div>

      {/* Generate Report Modal */}
      {showModal && (
        <div className="modal show d-block" tabIndex="-1" style={{ backgroundColor: 'rgba(0,0,0,0.5)' }}>
          <div className="modal-dialog modal-dialog-centered">
            <div className="modal-content">
              <div className="modal-header border-bottom">
                <h5 className="modal-title fw-bold">Generate Enterprise Intelligence Report</h5>
                <button type="button" className="btn-close" onClick={() => setShowModal(false)}></button>
              </div>
              <form onSubmit={handleGenerateReport}>
                <div className="modal-body">
                  <div className="mb-3">
                    <label className="form-label small fw-semibold">Report Focus *</label>
                    <select
                      className="form-select form-select-sm"
                      value={reportType}
                      onChange={(e) => setReportType(e.target.value)}
                    >
                      <option value="company_research">Company Research Intelligence Dossier</option>
                      <option value="document_summary">Document Executive Summary (RAG Synthesis)</option>
                    </select>
                  </div>

                  {reportType === 'company_research' ? (
                    <div className="mb-3">
                      <label className="form-label small fw-semibold">Select Target Account *</label>
                      <select
                        className="form-select form-select-sm"
                        value={selectedCompanyId}
                        onChange={(e) => setSelectedCompanyId(e.target.value)}
                        required
                      >
                        <option value="">-- Choose Researched Company --</option>
                        {companies.map((c) => (
                          <option key={c.id} value={c.id}>{c.name} ({c.industry || 'Account'})</option>
                        ))}
                      </select>
                      {companies.length === 0 && (
                        <small className="text-danger d-block mt-1" style={{ fontSize: '11px' }}>
                          No companies found. Please research a company first in "Company Research".
                        </small>
                      )}
                    </div>
                  ) : (
                    <div className="mb-3">
                      <label className="form-label small fw-semibold">Select Knowledge Base Document *</label>
                      <select
                        className="form-select form-select-sm"
                        value={selectedDocId}
                        onChange={(e) => setSelectedDocId(e.target.value)}
                        required
                      >
                        <option value="">-- Choose Uploaded Document --</option>
                        {documents.map((d) => (
                          <option key={d.id} value={d.id}>{d.title} ({d.file_name})</option>
                        ))}
                      </select>
                      {documents.length === 0 && (
                        <small className="text-danger d-block mt-1" style={{ fontSize: '11px' }}>
                          No documents found. Please upload documents in "Documents & RAG".
                        </small>
                      )}
                    </div>
                  )}

                  <div className="mb-3">
                    <label className="form-label small fw-semibold">Custom Report Title (Optional)</label>
                    <input
                      type="text"
                      className="form-control form-control-sm"
                      placeholder="e.g. Q3 Strategic Evaluation & Intelligence Dossier"
                      value={customTitle}
                      onChange={(e) => setCustomTitle(e.target.value)}
                    />
                  </div>
                </div>

                <div className="modal-footer border-top">
                  <button type="button" className="btn btn-enterprise-secondary" onClick={() => setShowModal(false)} disabled={generating}>
                    Cancel
                  </button>
                  <button type="submit" className="btn btn-enterprise-primary" disabled={generating}>
                    {generating ? (
                      <>
                        <span className="spinner-border spinner-border-sm me-2"></span>
                        Compiling Report...
                      </>
                    ) : (
                      'Generate Report'
                    )}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}

      {/* Report Reader Modal */}
      {selectedReport && (
        <div className="modal show d-block" tabIndex="-1" style={{ backgroundColor: 'rgba(0,0,0,0.5)' }}>
          <div className="modal-dialog modal-dialog-centered modal-xl modal-dialog-scrollable">
            <div className="modal-content">
              <div className="modal-header border-bottom">
                <div>
                  <h5 className="modal-title fw-bold text-primary">{selectedReport.title}</h5>
                  <small className="text-muted">
                    Generated on {new Date(selectedReport.created_at).toLocaleString()} • AI SDR Copilot Enterprise
                  </small>
                </div>
                <div className="d-flex gap-2">
                  <button
                    className="btn btn-sm btn-outline-primary"
                    onClick={() => handleDownloadPDF(selectedReport.id, selectedReport.title)}
                  >
                    <i className="bi bi-download me-1"></i> Download PDF
                  </button>
                  <button type="button" className="btn-close" onClick={() => setSelectedReport(null)}></button>
                </div>
              </div>
              <div className="modal-body p-4">
                <div className="p-3 bg-light border rounded mb-4">
                  <h6 className="fw-bold text-primary mb-1">Executive Summary</h6>
                  <p className="small mb-0" style={{ lineHeight: '1.6' }}>
                    {selectedReport.executive_summary || 'Executive summary generated from analysis.'}
                  </p>
                </div>

                <div className="markdown-body p-2" style={{ lineHeight: '1.7' }}>
                  <ReactMarkdown>{selectedReport.content}</ReactMarkdown>
                </div>

                {selectedReport.sources && selectedReport.sources.length > 0 && (
                  <div className="mt-4 pt-3 border-top">
                    <h6 className="fw-bold small text-muted text-uppercase mb-2">
                      <i className="bi bi-patch-check-fill text-success me-1"></i> Sources & Document References Consulted:
                    </h6>
                    <div className="d-flex flex-wrap gap-2">
                      {selectedReport.sources.map((s, idx) => (
                        <div key={idx} className="p-2 border rounded bg-light small">
                          <b className="text-dark">{s.source || s.file_name}</b>
                          {s.snippet && <div className="text-muted" style={{ fontSize: '11px' }}>"{s.snippet.slice(0, 100)}..."</div>}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
              <div className="modal-footer border-top">
                <button type="button" className="btn btn-enterprise-secondary" onClick={() => setSelectedReport(null)}>
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ReportsPage;
