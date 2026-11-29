import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import api from '../api/client';
import LoadingSpinner from '../components/LoadingSpinner';

const OutreachPage = () => {
  const [searchParams] = useSearchParams();
  const [companies, setCompanies] = useState([]);
  const [messages, setMessages] = useState([]);
  const [selectedMessage, setSelectedMessage] = useState(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [copied, setCopied] = useState(false);

  // Form states
  const [messageType, setMessageType] = useState('cold_email');
  const [companyId, setCompanyId] = useState('');
  const [targetRole, setTargetRole] = useState('Decision Maker / VP of Sales');
  const [tone, setTone] = useState('Professional & Consultative');

  // Active Editor states
  const [editSubject, setEditSubject] = useState('');
  const [editContent, setEditContent] = useState('');

  const fetchOutreachList = async () => {
    try {
      const res = await api.get('/api/outreach/messages/');
      const list = res.data.messages || [];
      setMessages(list);
      if (list.length > 0 && !selectedMessage) {
        selectMessageForEdit(list[0]);
      }
    } catch (err) {
      console.error(err);
      setError('Could not load outreach campaigns.');
    } finally {
      setLoading(false);
    }
  };

  const fetchCompanies = async () => {
    try {
      const res = await api.get('/api/research/companies/');
      const list = res.data.companies || [];
      setCompanies(list);
      const paramCompId = searchParams.get('company_id');
      if (paramCompId) {
        setCompanyId(paramCompId);
      }
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchOutreachList();
    fetchCompanies();
  }, [searchParams]);

  const selectMessageForEdit = (msg) => {
    setSelectedMessage(msg);
    setEditSubject(msg.subject || '');
    setEditContent(msg.content || '');
    setCopied(false);
  };

  const handleGenerate = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setGenerating(true);

    try {
      const res = await api.post('/api/outreach/generate/', {
        message_type: messageType,
        company_id: companyId || null,
        target_role: targetRole,
        tone: tone,
      });

      const newMsg = res.data.data;
      setSuccess('Outreach campaign synthesized and ready for editing!');
      setMessages([newMsg, ...messages]);
      selectMessageForEdit(newMsg);
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.error || 'Failed to generate outreach.');
    } finally {
      setGenerating(false);
    }
  };

  const handleSaveChanges = async () => {
    if (!selectedMessage) return;
    setSaving(true);
    setError('');
    setSuccess('');

    try {
      const res = await api.put(`/api/outreach/messages/${selectedMessage.id}/`, {
        subject: editSubject,
        content: editContent,
        target_role: targetRole,
      });

      const updated = res.data.data;
      setSuccess('Your edits were saved successfully.');
      setSelectedMessage(updated);
      setMessages(messages.map((m) => (m.id === updated.id ? updated : m)));
    } catch (err) {
      console.error(err);
      setError('Failed to save message edits.');
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (msgId) => {
    if (!window.confirm('Delete this outreach campaign?')) return;
    try {
      await api.delete(`/api/outreach/messages/${msgId}/`);
      const remaining = messages.filter((m) => m.id !== msgId);
      setMessages(remaining);
      if (selectedMessage?.id === msgId) {
        if (remaining.length > 0) selectMessageForEdit(remaining[0]);
        else {
          setSelectedMessage(null);
          setEditSubject('');
          setEditContent('');
        }
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleCopy = () => {
    const fullText = editSubject ? `Subject: ${editSubject}\n\n${editContent}` : editContent;
    navigator.clipboard.writeText(fullText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = (fmt) => {
    if (!selectedMessage) return;
    api.get(`/api/outreach/messages/${selectedMessage.id}/export/?format=${fmt}`, { responseType: 'blob' })
      .then((response) => {
        const mime = fmt === 'pdf' ? 'application/pdf' : 'text/plain';
        const blob = new Blob([response.data], { type: mime });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `outreach_${selectedMessage.id}.${fmt}`;
        document.body.appendChild(a);
        a.click();
        a.remove();
      })
      .catch((err) => {
        console.error(err);
        setError('Download failed.');
      });
  };

  return (
    <div>
      {/* Header */}
      <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-4">
        <div>
          <h4 className="fw-bold mb-1">AI Sales Outreach & Campaign Generator</h4>
          <p className="text-muted small mb-0">
            Generate hyper-personalized cold emails, follow-ups, LinkedIn InMails, and phone scripts using company intelligence.
          </p>
        </div>
      </div>

      {error && <div className="alert alert-danger py-2 mb-3"><i className="bi bi-exclamation-circle me-2"></i>{error}</div>}
      {success && <div className="alert alert-success py-2 mb-3"><i className="bi bi-check-circle me-2"></i>{success}</div>}

      <div className="row g-4">
        {/* Left Column: Form & History */}
        <div className="col-12 col-lg-5">
          {/* Generation Config Card */}
          <div className="enterprise-card mb-4">
            <h6 className="card-title-clean mb-3">
              <i className="bi bi-magic text-primary"></i> Create Outreach Campaign
            </h6>

            <form onSubmit={handleGenerate}>
              <div className="mb-3">
                <label className="form-label small fw-semibold">Target Account Context</label>
                <select
                  className="form-select form-select-sm"
                  value={companyId}
                  onChange={(e) => setCompanyId(e.target.value)}
                >
                  <option value="">General Enterprise Prospect (Unassigned)</option>
                  {companies.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name} ({c.industry || 'Account'})
                    </option>
                  ))}
                </select>
                <small className="text-muted" style={{ fontSize: '11px' }}>
                  Injects company overview, pain points, and product offerings into your outreach.
                </small>
              </div>

              <div className="mb-3">
                <label className="form-label small fw-semibold">Outreach Format *</label>
                <select
                  className="form-select form-select-sm"
                  value={messageType}
                  onChange={(e) => setMessageType(e.target.value)}
                >
                  <option value="cold_email">Cold Email (First-Contact)</option>
                  <option value="follow_up">Follow-Up Email Sequence</option>
                  <option value="value_prop">Sales Value Proposition Memo</option>
                  <option value="linkedin">LinkedIn Connection & InMail</option>
                  <option value="call_script">Phone Cold Call Pitch</option>
                  <option value="meeting_req">Executive Meeting Request</option>
                </select>
              </div>

              <div className="mb-3">
                <label className="form-label small fw-semibold">Target Buyer Persona / Role</label>
                <input
                  type="text"
                  className="form-control form-control-sm"
                  placeholder="e.g. VP of Sales, Chief Technology Officer, Head of Ops"
                  value={targetRole}
                  onChange={(e) => setTargetRole(e.target.value)}
                />
              </div>

              <div className="mb-3">
                <label className="form-label small fw-semibold">Tone & Style</label>
                <select
                  className="form-select form-select-sm"
                  value={tone}
                  onChange={(e) => setTone(e.target.value)}
                >
                  <option value="Professional & Consultative">Professional & Consultative (Recommended)</option>
                  <option value="Bold & Direct">Bold & Direct (Fast ROI)</option>
                  <option value="Friendly & Relatable">Friendly & Relatable (High Rapport)</option>
                  <option value="Technical & Data-Driven">Technical & Data-Driven (Engineering Focus)</option>
                </select>
              </div>

              <button
                type="submit"
                className="btn btn-enterprise-primary w-100"
                disabled={generating}
              >
                {generating ? (
                  <>
                    <span className="spinner-border spinner-border-sm me-2" role="status"></span>
                    Synthesizing Outreach Copy...
                  </>
                ) : (
                  <>
                    <i className="bi bi-sparkles me-1"></i> Generate Sales Outreach
                  </>
                )}
              </button>
            </form>
          </div>

          {/* Past Campaigns List */}
          <div className="enterprise-card">
            <h6 className="card-title-clean mb-3">
              <i className="bi bi-clock-history text-secondary"></i> Saved Campaigns ({messages.length})
            </h6>

            {loading ? (
              <LoadingSpinner message="Loading campaigns..." />
            ) : messages.length > 0 ? (
              <div className="d-flex flex-column gap-2" style={{ maxHeight: '340px', overflowY: 'auto' }}>
                {messages.map((m) => (
                  <div
                    key={m.id}
                    className={`p-2 rounded border cursor-pointer d-flex align-items-center justify-content-between ${
                      selectedMessage?.id === m.id ? 'bg-primary-subtle border-primary text-primary fw-semibold' : 'bg-light hover-subtle'
                    }`}
                    onClick={() => selectMessageForEdit(m)}
                    style={{ fontSize: '13px' }}
                  >
                    <div className="text-truncate flex-1">
                      <div className="text-truncate">{m.subject || m.message_type_display}</div>
                      <small className="text-muted" style={{ fontSize: '11px' }}>
                        {m.company_name} • {m.message_type_display}
                      </small>
                    </div>
                    <button
                      className="btn btn-link text-muted p-0 ms-2"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDelete(m.id);
                      }}
                      title="Delete campaign"
                    >
                      <i className="bi bi-trash"></i>
                    </button>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-4 text-muted small">
                No outreach campaigns generated yet.
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Editable Preview & Action Panel */}
        <div className="col-12 col-lg-7">
          {selectedMessage ? (
            <div className="enterprise-card">
              {/* Header with Format and Action Buttons */}
              <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-2 pb-3 mb-3 border-bottom">
                <div>
                  <div className="d-flex align-items-center gap-2">
                    <span className="badge bg-primary-subtle text-primary border border-primary-subtle">
                      {selectedMessage.message_type_display}
                    </span>
                    <span className="fw-semibold small text-muted">
                      Target: {selectedMessage.company_name} ({selectedMessage.target_role})
                    </span>
                  </div>
                </div>

                <div className="d-flex flex-wrap gap-2">
                  <button
                    className="btn btn-sm btn-outline-secondary"
                    onClick={handleCopy}
                    title="Copy full copy to clipboard"
                  >
                    <i className={`bi ${copied ? 'bi-check-lg text-success' : 'bi-clipboard'} me-1`}></i>
                    {copied ? 'Copied!' : 'Copy'}
                  </button>
                  <button
                    className="btn btn-sm btn-outline-primary"
                    onClick={() => handleDownload('pdf')}
                    title="Export as PDF"
                  >
                    <i className="bi bi-file-earmark-pdf me-1"></i> PDF
                  </button>
                  <button
                    className="btn btn-sm btn-outline-secondary"
                    onClick={() => handleDownload('txt')}
                    title="Export as TXT"
                  >
                    <i className="bi bi-file-earmark-text me-1"></i> TXT
                  </button>
                  <button
                    className="btn btn-sm btn-enterprise-primary"
                    onClick={handleSaveChanges}
                    disabled={saving}
                  >
                    {saving ? (
                      <span className="spinner-border spinner-border-sm me-1" role="status"></span>
                    ) : (
                      <i className="bi bi-save me-1"></i>
                    )}
                    Save Edits
                  </button>
                </div>
              </div>

              {/* Editable Fields */}
              <div className="mb-3">
                <label className="form-label small fw-semibold text-muted text-uppercase">Subject Line</label>
                <input
                  type="text"
                  className="form-control"
                  value={editSubject}
                  onChange={(e) => setEditSubject(e.target.value)}
                  placeholder="Subject line..."
                />
              </div>

              <div className="mb-3">
                <div className="d-flex justify-content-between align-items-center mb-1">
                  <label className="form-label small fw-semibold text-muted text-uppercase mb-0">
                    Message Body (Edit directly before sending)
                  </label>
                  <small className="text-muted" style={{ fontSize: '11px' }}>
                    {editContent.length} characters • {editContent.split(/\s+/).filter(Boolean).length} words
                  </small>
                </div>
                <textarea
                  className="form-control"
                  rows="15"
                  style={{ fontFamily: 'Inter, sans-serif', fontSize: '13.5px', lineHeight: '1.6' }}
                  value={editContent}
                  onChange={(e) => setEditContent(e.target.value)}
                ></textarea>
              </div>

              <div className="p-3 bg-light rounded border d-flex align-items-center justify-content-between">
                <div className="small text-muted">
                  <i className="bi bi-shield-lock-fill text-success me-1"></i>
                  Grounding: <b>{selectedMessage.company_name}</b> business model, products & verified RAG context.
                </div>
                <button
                  className="btn btn-enterprise-primary btn-sm"
                  onClick={handleSaveChanges}
                  disabled={saving}
                >
                  <i className="bi bi-check2-circle me-1"></i> Confirm & Save
                </button>
              </div>
            </div>
          ) : (
            <div className="enterprise-card text-center py-5">
              <i className="bi bi-send fs-1 text-muted d-block mb-3"></i>
              <h5 className="fw-bold">No Outreach Message Selected</h5>
              <p className="text-muted small">
                Configure your outreach parameters on the left and click "Generate Sales Outreach" to synthesize custom copy.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default OutreachPage;
