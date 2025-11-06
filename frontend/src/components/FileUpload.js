import React, { useState } from 'react';

function FileUpload({ onUploadSuccess }) {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [dragActive, setDragActive] = useState(false);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:5000/api/case/upload', {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();

      if (data.success) {
        onUploadSuccess(data);
        setFile(null);
      } else {
        alert('Upload failed: ' + (data.error || 'Unknown error'));
      }
    } catch (error) {
      console.error('Upload error:', error);
      alert('Upload failed: ' + error.message);
    } finally {
      setUploading(false);
    }
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  };

  return (
    <div className="file-upload-container">
      <h3>📄 Upload Case File</h3>
      
      <div 
        className={`drop-zone ${dragActive ? 'active' : ''} ${file ? 'has-file' : ''}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        {!file ? (
          <>
            <div className="upload-icon">📁</div>
            <p>Drag & drop your case file here</p>
            <p className="upload-hint">or</p>
            <label className="file-select-button">
              Choose File
              <input 
                type="file" 
                accept=".pdf,.txt,.docx"
                onChange={handleFileChange}
                style={{ display: 'none' }}
              />
            </label>
            <p className="file-types">Supported: PDF, TXT, DOCX (Max 10MB)</p>
          </>
        ) : (
          <div className="file-info">
            <div className="file-icon">
              {file.name.endsWith('.pdf') ? '📕' : 
               file.name.endsWith('.docx') ? '📘' : '📄'}
            </div>
            <div className="file-details">
              <p className="file-name">{file.name}</p>
              <p className="file-size">{formatFileSize(file.size)}</p>
            </div>
            <button 
              className="remove-file-btn"
              onClick={() => setFile(null)}
              disabled={uploading}
            >
              ✕
            </button>
          </div>
        )}
      </div>

      {file && (
        <button 
          className="upload-button"
          onClick={handleUpload}
          disabled={uploading}
        >
          {uploading ? (
            <>
              <span className="spinner-small"></span>
              Analyzing...
            </>
          ) : (
            <>
              <span>🚀</span>
              Upload & Analyze Case
            </>
          )}
        </button>
      )}
    </div>
  );
}

export default FileUpload;
