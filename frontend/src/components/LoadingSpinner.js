import React from 'react';

const LoadingSpinner = ({ message = 'Loading intelligence...' }) => {
  return (
    <div className="d-flex flex-column align-items-center justify-content-center p-5">
      <div className="spinner-border text-primary mb-3" style={{ width: '2.5rem', height: '2.5rem' }} role="status">
        <span className="visually-hidden">Loading...</span>
      </div>
      <div className="text-muted small fw-medium">{message}</div>
    </div>
  );
};

export default LoadingSpinner;
