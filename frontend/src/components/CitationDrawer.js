import React from 'react';

const CitationDrawer = ({ citation, onClose }) => {
  if (!citation) return null;

  return (
    <>
      {/* Backdrop */}
      <div
        className="modal-backdrop fade show"
        style={{ zIndex: 1055, opacity: 0.3 }}
        onClick={onClose}
      ></div>

      {/* Drawer */}
      <div className="citation-drawer p-4">
        <div className="d-flex align-items-center justify-content-between mb-3 pb-2 border-bottom">
          <div className="d-flex align-items-center gap-2">
            <i className="bi bi-patch-check-fill text-primary fs-5"></i>
            <h6 className="mb-0 fw-bold">Verified RAG Source Citation</h6>
          </div>
          <button
            type="button"
            className="btn-close small"
            aria-label="Close"
            onClick={onClose}
          ></button>
        </div>

        <div className="mb-3">
          <label className="text-muted small fw-semibold text-uppercase">Document Name</label>
          <div className="fw-bold text-primary mt-1">
            <i className="bi bi-file-earmark-pdf me-1 text-danger"></i>
            {citation.file_name || citation.title || 'Source Document'}
          </div>
        </div>

        <div className="row g-2 mb-3">
          <div className="col-6">
            <div className="p-2 border rounded bg-light">
              <span className="text-muted d-block" style={{ fontSize: '11px' }}>Page / Section</span>
              <span className="fw-bold fs-6">Page {citation.page_number || '1'}</span>
            </div>
          </div>
          <div className="col-6">
            <div className="p-2 border rounded bg-light">
              <span className="text-muted d-block" style={{ fontSize: '11px' }}>Relevance Match</span>
              <span className="fw-bold fs-6 text-success">
                {citation.relevance_score ? `${(citation.relevance_score * 100).toFixed(0)}%` : 'Verified Match'}
              </span>
            </div>
          </div>
        </div>

        <div className="mb-4">
          <label className="text-muted small fw-semibold text-uppercase">Extracted Knowledge Base Snippet</label>
          <div className="p-3 border rounded mt-1 bg-subtle" style={{ maxHeight: '280px', overflowY: 'auto', fontSize: '13.5px', lineHeight: '1.6' }}>
            <blockquote className="mb-0 fst-italic">
              "{citation.snippet || citation.text || 'No snippet preview available.'}"
            </blockquote>
          </div>
        </div>

        <div className="mt-auto pt-3 border-top d-flex gap-2">
          <button className="btn btn-enterprise-secondary w-100" onClick={onClose}>
            Close Inspector
          </button>
        </div>
      </div>
    </>
  );
};

export default CitationDrawer;
