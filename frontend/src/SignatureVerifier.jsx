import React, { useState, useRef } from 'react';
import './SignatureVerifier.css';

const SignatureVerifier = () => {
  const [file1, setFile1] = useState(null);
  const [file2, setFile2] = useState(null);
  const [preview1, setPreview1] = useState(null);
  const [preview2, setPreview2] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [threshold, setThreshold] = useState(0.55);
  
  const canvas1Ref = useRef(null);
  const canvas2Ref = useRef(null);

  const handleFileSelect = (event, setFile, setPreview, canvasRef) => {
    const file = event.target.files[0];
    if (file) {
      if (!file.type.startsWith('image/')) {
        setError('Please select a valid image file');
        return;
      }

      setFile(file);
      setError(null);
      
      const reader = new FileReader();
      reader.onload = (e) => {
        setPreview(e.target.result);
        
        const img = new Image();
        img.onload = () => {
          const canvas = canvasRef.current;
          const ctx = canvas.getContext('2d');
          
          const maxWidth = 220;
          const maxHeight = 280;
          let width = img.width;
          let height = img.height;
          
          if (width > height) {
            if (width > maxWidth) {
              height = Math.round((height * maxWidth) / width);
              width = maxWidth;
            }
          } else {
            if (height > maxHeight) {
              width = Math.round((width * maxHeight) / height);
              height = maxHeight;
            }
          }
          
          canvas.width = width;
          canvas.height = height;
          ctx.drawImage(img, 0, 0, width, height);
        };
        img.src = e.target.result;
      };
      reader.readAsDataURL(file);
    }
  };

  const handleVerify = async () => {
    if (!file1 || !file2) {
      setError('Please upload both signature images');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const formData = new FormData();
      formData.append('file1', file1);
      formData.append('file2', file2);
      // Send threshold as a number string to ensure proper conversion
      formData.append('threshold', String(threshold));

      const response = await fetch('http://localhost:8001/verify', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Verification failed');
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message || 'An error occurred during verification');
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setFile1(null);
    setFile2(null);
    setPreview1(null);
    setPreview2(null);
    setResult(null);
    setError(null);
    setThreshold(0.55);
  };

  const getDecisionColor = (decision) => {
    return decision === 'genuine' ? '#10b981' : '#ef4444';
  };

  return (
    <div className="app-container">
      {/* Background Elements */}
      <div className="bg-gradient"></div>
      <div className="bg-blur-1"></div>
      <div className="bg-blur-2"></div>

      <div className="main-wrapper">
        {/* Header Section */}
        <header className="app-header">
          <div className="header-content">
            <h1 className="app-title">
              Signature Verification
            </h1>
            <p className="app-subtitle">Advanced CNN-based forensic analysis using Siamese Networks</p>
          </div>
        </header>

        {/* Main Content */}
        <main className="app-main">
          {/* Upload Section */}
          <section className="upload-section">
            <div className="section-label">Step 1: Upload Signatures</div>
            
            <div className="upload-container">
              <div className="upload-item">
                <label className="upload-box" htmlFor="file1-input">
                  <input
                    type="file"
                    id="file1-input"
                    accept="image/*"
                    onChange={(e) => handleFileSelect(e, setFile1, setPreview1, canvas1Ref)}
                  />
                  <div className="upload-icon">📄</div>
                  <div className="upload-text">
                    <p className="upload-main">Click to upload</p>
                    <p className="upload-sub">or drag and drop</p>
                  </div>
                  <p className="upload-hint">PNG, JPG, BMP (Max 10MB)</p>
                </label>
                {preview1 && (
                  <div className="preview-box">
                    <canvas ref={canvas1Ref}></canvas>
                  </div>
                )}
              </div>

              <div className="upload-item">
                <label className="upload-box" htmlFor="file2-input">
                  <input
                    type="file"
                    id="file2-input"
                    accept="image/*"
                    onChange={(e) => handleFileSelect(e, setFile2, setPreview2, canvas2Ref)}
                  />
                  <div className="upload-icon">📄</div>
                  <div className="upload-text">
                    <p className="upload-main">Click to upload</p>
                    <p className="upload-sub">or drag and drop</p>
                  </div>
                  <p className="upload-hint">PNG, JPG, BMP (Max 10MB)</p>
                </label>
                {preview2 && (
                  <div className="preview-box">
                    <canvas ref={canvas2Ref}></canvas>
                  </div>
                )}
              </div>
            </div>
          </section>

          {/* Threshold Control Section */}
          <section className="threshold-section">
            <div className="section-label">Step 2: Adjust Threshold</div>
            <div className="threshold-box">
              <div className="threshold-header">
                <label htmlFor="threshold-slider">Similarity Threshold</label>
                <span className="threshold-display">{threshold.toFixed(3)}</span>
              </div>
              <input
                id="threshold-slider"
                type="range"
                min="0"
                max="1"
                step="0.01"
                value={threshold}
                onChange={(e) => setThreshold(parseFloat(e.target.value))}
                className="slider"
              />
              <div className="threshold-guide">
                <span>More Strict</span>
                <span>More Lenient</span>
              </div>
            </div>
          </section>

          {/* Error Message */}
          {error && (
            <div className="error-box">
              <span className="error-icon">⚠</span>
              <span className="error-text">{error}</span>
            </div>
          )}

          {/* Action Buttons */}
          <section className="actions-section">
            <button
              onClick={handleVerify}
              disabled={!file1 || !file2 || loading}
              className={`btn btn-primary ${loading ? 'loading' : ''}`}
            >
              {loading ? (
                <>
                  <span className="spinner"></span>
                  Verifying...
                </>
              ) : (
                <>
                  <span className="btn-icon">→</span>
                  Verify Signatures
                </>
              )}
            </button>
            <button
              onClick={handleClear}
              className="btn btn-secondary"
            >
              <span className="btn-icon">↺</span>
              Clear All
            </button>
          </section>

          {/* Results Section */}
          {result && (
            <section className="result-section">
              <div className="section-label">Verification Result</div>
              
              <div className={`result-card result-${result.decision}`}>
                <div className="result-header">
                  <div className={`result-badge ${result.decision}`}>
                    {result.decision === 'genuine' ? '✓' : '✗'}
                  </div>
                  <div className="result-title">
                    <h2>{result.decision === 'genuine' ? 'GENUINE' : 'FORGED'}</h2>
                    <p>{result.decision === 'genuine' ? 'Signatures match' : 'Signatures do not match'}</p>
                  </div>
                </div>

                <div className="result-metrics">
                  <div className="metric-card">
                    <div className="metric-label">Similarity</div>
                    <div className="metric-value">{(result.similarity || 0).toFixed(4)}</div>
                    <div className="metric-bar">
                      <div
                        className="metric-fill"
                        style={{
                          width: `${(result.similarity || 0) * 100}%`,
                          backgroundColor: (result.distance || 999) <= (result.threshold_used || 0.5) ? '#10b981' : '#ef4444'
                        }}
                      ></div>
                    </div>
                  </div>

                  <div className="metric-card">
                    <div className="metric-label">Distance</div>
                    <div className="metric-value">{(result.distance || 0).toFixed(4)}</div>
                  </div>

                  <div className="metric-card">
                    <div className="metric-label">Confidence</div>
                    <div className="metric-value">{((result.confidence || 0) * 100).toFixed(1)}%</div>
                  </div>

                  <div className="metric-card">
                    <div className="metric-label">Threshold</div>
                    <div className="metric-value">{(result.threshold_used || 0.5).toFixed(4)}</div>
                  </div>
                </div>

                <div className="result-explanation">
                  <p>
                    {result.decision === 'genuine'
                      ? `The signatures are similar. Distance (${(result.distance || 0).toFixed(4)}) is below threshold (${(result.threshold_used || 0.5).toFixed(4)})`
                      : `The signatures differ. Distance (${(result.distance || 0).toFixed(4)}) exceeds threshold (${(result.threshold_used || 0.5).toFixed(4)})`}
                  </p>
                </div>
              </div>
            </section>
          )}


        </main>

        {/* Footer */}
        <footer className="app-footer">
          <p>Signature Verification System | Advanced Biometric Analysis</p>
        </footer>
      </div>
    </div>
  );
};

export default SignatureVerifier;
