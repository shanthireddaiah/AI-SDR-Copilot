import React, { useState, useEffect, useRef } from 'react';
import api from '../api/client';
import LoadingSpinner from '../components/LoadingSpinner';

const DocumentsPage = () => {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [selectedDoc, setSelectedDoc] = useState(null);

  const fileInputRef = useRef(null);

  const fetchDocuments = async () => {
    try {
      const params = {};
      if (search) params.search = search;
      if (statusFilter) params.status = statusFilter;

      const res = await api.get('/api/documents/', { params });
      setDocuments(res.data.documents || []);
    } catch (err) {
      console.error(err);
      setError('Could not load documents from server.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, [search, statusFilter]);

  const handleFileUpload = async (file) => {
    if (!file) return;

    setError('');
    setSuccess('');
    setUploading(true);

    const formData = new FormData();
    formData.append('file', file);
    formData.append('title', file.name.replace(/\.[^/.]+$/, '').replace(/[-_]/g, ' '));
    formData.append('category', 'Collateral');

    try {
      const res = await api.post('/api/documents/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setSuccess(res.data.message || `File '${file.name}' uploaded and indexed successfully!`);
      fetchDocuments();
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.error || `Upload failed for '${file.name}'.`);
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleDelete = async (docId, fileName) => {
    if (!window.confirm(`Are you sure you want to delete '${fileName}'? All associated ChromaDB vectors will be purged.`)) {
      return;
    }

    try {
      await api.delete(`/api/documents/${docId}/`);
      setSuccess(`Document '${fileName}' and vector embeddings purged successfully.`);
      setDocuments((prev) => prev.filter((d) => d.id !== docId));
    } catch (err) {
      console.error(err);
      setError('Failed to delete document.');
    }
  };

  const handleReindex = async (docId, fileName) => {
    try {
      setSuccess(`Re-indexing '${fileName}'...`);
      const res = await api.post(`/api/documents/${docId}/reindex/`);
      setSuccess(res.data.message || `Document '${fileName}' re-indexed successfully!`);
      fetchDocuments();
    } catch (err) {
      console.error(err);
      setError(`Re-indexing failed for '${fileName}'.`);
    }
  };

  const getFileIcon = (fileType) => {
    switch (fileType) {
      case 'pdf':
        return 'bi-file-earmark-pdf-fill text-danger';
      case 'docx':
        return 'bi-file-earmark-word-fill text-primary';
      case 'xlsx':
      case 'csv':
        return 'bi-file-earmark-excel-fill text-success';
      case 'txt':
        return 'bi-file-earmark-text-fill text-secondary';
      default:
        return 'bi-file-earmark-fill text-muted';
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'indexed':
        return <span className="badge-status badge-status-indexed"><i className="bi bi-check2-circle"></i> Indexed</span>;
      case 'processing':
        return <span className="badge-status badge-status-processing"><i className="bi bi-arrow-repeat spin"></i> Processing</span>;
      case 'failed':
        return <span className="badge-status badge-status-failed"><i className="bi bi-exclamation-triangle"></i> Failed</span>;
      default:
        return <span className="badge-status badge-status-pending"><i className="bi bi-clock"></i> Pending</span>;
    }
  };

  return (
    <div>
      {/* Header */}
      <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-4">
        <div>
          <h4 className="fw-bold mb-1">Knowledge Base & Document Management</h4>
          <p className="text-muted small mb-0">
            Upload enterprise sales collaterals, brochures, and data sheets. Text is automatically parsed and embedded into ChromaDB.
          </p>
        </div>
        <button
          className="btn btn-enterprise-primary"
          onClick={() => fileInputRef.current?.click()}
          disabled={uploading}
        >
          <i className="bi bi-cloud-arrow-up-fill"></i>
          {uploading ? 'Processing & Indexing...' : 'Upload Document'}
        </button>
        <input
          type="file"
          ref={fileInputRef}
          style={{ display: 'none' }}
          accept=".pdf,.docx,.doc,.xlsx,.xls,.csv,.txt"
          onChange={(e) => e.target.files?.[0] && handleFileUpload(e.target.files[0])}
        />
      </div>

      {/* Notifications */}
      {error && <div className="alert alert-danger alert-dismissible py-2 mb-3"><i className="bi bi-exclamation-circle me-2"></i>{error}</div>}
      {success && <div className="alert alert-success alert-dismissible py-2 mb-3"><i className="bi bi-check-circle me-2"></i>{success}</div>}

      {/* Drag & Drop Upload Zone */}
      <div
        className="upload-dropzone mb-4"
        onClick={() => fileInputRef.current?.click()}
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          if (e.dataTransfer.files?.[0]) handleFileUpload(e.dataTransfer.files[0]);
        }}
      >
        <div className="d-flex flex-column align-items-center">
          <div className="rounded-circle bg-primary-subtle text-primary p-3 mb-2" style={{ width: '60px', height: '60px' }}>
            <i className="bi bi-file-earmark-arrow-up-fill fs-3"></i>
          </div>
          <h6 className="fw-bold mb-1">Click to browse or drag and drop files here</h6>
          <p className="text-muted small mb-2">
            Supported enterprise formats: <b>PDF, Word (.docx), Excel (.xlsx), CSV, Plain Text (.txt)</b> (Max: 25MB)
          </p>
          <span className="badge bg-light text-secondary border small">
            <i className="bi bi-shield-lock-fill text-success me-1"></i> User-Private ChromaDB Storage
          </span>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="enterprise-card p-3 mb-4">
        <div className="row g-2 align-items-center">
          <div className="col-12 col-md-6">
            <div className="input-group input-group-sm">
              <span className="input-group-text bg-light border-end-0">
                <i className="bi bi-search text-muted"></i>
              </span>
              <input
                type="text"
                className="form-control border-start-0"
                placeholder="Search document name or description..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
          </div>
          <div className="col-6 col-md-3">
            <select
              className="form-select form-select-sm"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
            >
              <option value="">All Index Statuses</option>
              <option value="indexed">Indexed (Ready)</option>
              <option value="processing">Processing</option>
              <option value="failed">Failed</option>
              <option value="pending">Pending</option>
            </select>
          </div>
          <div className="col-6 col-md-3 text-end">
            <span className="text-muted small">
              Total: <b>{documents.length}</b> documents
            </span>
          </div>
        </div>
      </div>

      {/* Document Table */}
      <div className="enterprise-card p-0 overflow-hidden">
        {loading ? (
          <LoadingSpinner message="Loading document repository..." />
        ) : documents.length > 0 ? (
          <div className="table-responsive">
            <table className="enterprise-table">
              <thead>
                <tr>
                  <th>Document Name</th>
                  <th>Format</th>
                  <th>Pages / Scope</th>
                  <th>Size</th>
                  <th>Vector Chunks</th>
                  <th>Index Status</th>
                  <th>Uploaded</th>
                  <th className="text-end">Actions</th>
                </tr>
              </thead>
              <tbody>
                {documents.map((doc) => (
                  <tr key={doc.id}>
                    <td>
                      <div className="d-flex align-items-center gap-2">
                        <i className={`bi ${getFileIcon(doc.file_type)} fs-5`}></i>
                        <div>
                          <div className="fw-semibold text-primary">{doc.title}</div>
                          <div className="text-muted" style={{ fontSize: '11px' }}>{doc.file_name}</div>
                        </div>
                      </div>
                    </td>
                    <td>
                      <span className="badge bg-light text-secondary border text-uppercase" style={{ fontSize: '11px' }}>
                        {doc.file_type}
                      </span>
                    </td>
                    <td className="small">
                      <b>{doc.page_count || 1}</b> {doc.file_type === 'xlsx' || doc.file_type === 'csv' ? 'sheets/ranges' : 'pages'}
                    </td>
                    <td className="small text-muted">{doc.human_file_size || 'N/A'}</td>
                    <td>
                      <span className="badge bg-primary-subtle text-primary border border-primary-subtle">
                        {doc.chunk_count} chunks
                      </span>
                    </td>
                    <td>{getStatusBadge(doc.status)}</td>
                    <td className="small text-muted">
                      {new Date(doc.uploaded_at).toLocaleDateString()}
                    </td>
                    <td className="text-end">
                      <div className="btn-group btn-group-sm">
                        <button
                          className="btn btn-outline-secondary"
                          title="View Details & Summary"
                          onClick={() => setSelectedDoc(doc)}
                        >
                          <i className="bi bi-info-circle"></i>
                        </button>
                        <button
                          className="btn btn-outline-primary"
                          title="Re-Index ChromaDB Vectors"
                          onClick={() => handleReindex(doc.id, doc.file_name)}
                        >
                          <i className="bi bi-arrow-clockwise"></i>
                        </button>
                        <button
                          className="btn btn-outline-danger"
                          title="Purge Document & Vectors"
                          onClick={() => handleDelete(doc.id, doc.file_name)}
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
            <i className="bi bi-folder-x fs-1 text-muted d-block mb-3"></i>
            <h6 className="fw-bold">No documents uploaded yet</h6>
            <p className="text-muted small mb-3">
              Upload PDF brochures, Word briefs, Excel sales figures, or TXT notes to power your AI SDR Copilot.
            </p>
            <button
              className="btn btn-enterprise-primary btn-sm"
              onClick={() => fileInputRef.current?.click()}
            >
              Upload First Document
            </button>
          </div>
        )}
      </div>

      {/* Document Detail Modal */}
      {selectedDoc && (
        <div className="modal show d-block" tabIndex="-1" style={{ backgroundColor: 'rgba(0,0,0,0.5)' }}>
          <div className="modal-dialog modal-dialog-centered modal-lg">
            <div className="modal-content">
              <div className="modal-header border-bottom">
                <h5 className="modal-title fw-bold">
                  <i className={`bi ${getFileIcon(selectedDoc.file_type)} me-2`}></i>
                  {selectedDoc.title}
                </h5>
                <button type="button" className="btn-close" onClick={() => setSelectedDoc(null)}></button>
              </div>
              <div className="modal-body">
                <div className="row g-3 mb-3">
                  <div className="col-sm-4">
                    <small className="text-muted d-block">Original Filename</small>
                    <span className="fw-semibold small">{selectedDoc.file_name}</span>
                  </div>
                  <div className="col-sm-4">
                    <small className="text-muted d-block">Pages / Sections</small>
                    <span className="fw-semibold small">{selectedDoc.page_count}</span>
                  </div>
                  <div className="col-sm-4">
                    <small className="text-muted d-block">Vector Chunks in ChromaDB</small>
                    <span className="fw-semibold small text-primary">{selectedDoc.chunk_count} chunks</span>
                  </div>
                </div>

                <div className="mb-3">
                  <label className="text-muted small fw-semibold text-uppercase">Extracted Content Preview & Executive Summary</label>
                  <div className="p-3 bg-light border rounded small mt-1" style={{ maxHeight: '200px', overflowY: 'auto' }}>
                    {selectedDoc.summary || 'Summary generated during indexing.'}
                  </div>
                </div>

                {selectedDoc.error_message && (
                  <div className="alert alert-danger small py-2">
                    <b>Indexing Error:</b> {selectedDoc.error_message}
                  </div>
                )}
              </div>
              <div className="modal-footer border-top">
                <button type="button" className="btn btn-enterprise-secondary" onClick={() => setSelectedDoc(null)}>
                  Close
                </button>
                <a href={`/chat`} className="btn btn-enterprise-primary">
                  <i className="bi bi-chat-dots me-1"></i> Ask Copilot About This Document
                </a>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DocumentsPage;
