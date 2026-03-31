import { useState, useEffect, useCallback, useRef } from 'react';
import {
  Upload,
  FileText,
  Download,
  Trash2,
  RefreshCw,
  LayoutDashboard,
  ArrowRight,
  CheckCircle,
  XCircle,
  Clock,
  Loader2,
} from 'lucide-react';
import apiService from './api';
import type { Conversion, FormatInfo, Toast } from './types';

function App() {
  const [conversions, setConversions] = useState<Conversion[]>([]);
  const [formats, setFormats] = useState<FormatInfo[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isUploading, setIsUploading] = useState(false);
  const [isDragOver, setIsDragOver] = useState(false);
  const [selectedFormat, setSelectedFormat] = useState('pdf');
  const [toasts, setToasts] = useState<Toast[]>([]);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const pollingRef = useRef<NodeJS.Timeout | null>(null);

  const loadConversions = useCallback(async () => {
    try {
      const data = await apiService.getConversions();
      setConversions(data.conversions);
    } catch (error) {
      console.error('Failed to load conversions:', error);
    }
  }, []);

  const loadFormats = useCallback(async () => {
    try {
      const data = await apiService.getFormats();
      setFormats(data.formats);
      const pdfFormat = data.formats.find((f) => f.extension === 'pdf');
      if (pdfFormat) {
        setSelectedFormat('pdf');
      }
    } catch (error) {
      console.error('Failed to load formats:', error);
    }
  }, []);

  useEffect(() => {
    const init = async () => {
      await loadFormats();
      await loadConversions();
      setIsLoading(false);
    };
    init();
  }, [loadFormats, loadConversions]);

  useEffect(() => {
    const hasActiveConversions = conversions.some(
      (c) => c.status === 'queued' || c.status === 'processing' || c.status === 'pending'
    );

    if (hasActiveConversions) {
      pollingRef.current = setInterval(async () => {
        await loadConversions();
      }, 2000);
    } else if (pollingRef.current) {
      clearInterval(pollingRef.current);
      pollingRef.current = null;
    }

    return () => {
      if (pollingRef.current) {
        clearInterval(pollingRef.current);
      }
    };
  }, [conversions, loadConversions]);

  const addToast = (type: 'success' | 'error', message: string) => {
    const id = Date.now().toString();
    setToasts((prev) => [...prev, { id, type, message }]);
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, 5000);
  };

  const handleFileSelect = async (files: FileList | null) => {
    if (!files || files.length === 0) return;

    setIsUploading(true);
    try {
      for (const file of Array.from(files)) {
        const conversion = await apiService.uploadFile(file, selectedFormat);
        setConversions((prev) => [conversion, ...prev]);
        addToast('success', `Started converting ${file.name}`);
      }
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Upload failed';
      addToast('error', message);
    } finally {
      setIsUploading(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    handleFileSelect(e.dataTransfer.files);
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
  };

  const handleDelete = async (id: string) => {
    try {
      await apiService.deleteConversion(id);
      setConversions((prev) => prev.filter((c) => c.id !== id));
      addToast('success', 'Conversion deleted');
    } catch {
      addToast('error', 'Failed to delete conversion');
    }
  };

  const handleDownload = (conversion: Conversion) => {
    if (!conversion.download_url) return;
    window.open(conversion.download_url, '_blank');
  };

  const getStatusIcon = (status: Conversion['status']) => {
    switch (status) {
      case 'completed':
        return <CheckCircle size={16} />;
      case 'error':
        return <XCircle size={16} />;
      case 'processing':
      case 'queued':
      case 'pending':
        return <Clock size={16} />;
      default:
        return <Clock size={16} />;
    }
  };

  const formatFileSize = (bytes: number | null): string => {
    if (!bytes) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
  };

  const formatDate = (dateString: string): string => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const availableFormats = formats
    .filter((f) => f.can_convert_to.length > 0)
    .map((f) => f.extension);

  if (isLoading) {
    return (
      <div className="loading-overlay">
        <div className="loading-content">
          <div className="loading-spinner" />
          <p className="loading-text">Loading DocuShift...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="app">
      <header className="header">
        <div className="logo">
          <div className="logo-icon">
            <FileText size={20} />
          </div>
          DocuShift
        </div>
        <nav className="nav">
          <a href="#" className="nav-link active">
            <LayoutDashboard size={18} />
            Dashboard
          </a>
        </nav>
      </header>

      <main className="main">
        <section className="hero">
          <h1 className="hero-title">Transform Documents</h1>
          <p className="hero-subtitle">
            Convert your files between formats instantly. Drop your document and
            choose your target format.
          </p>

          <div
            className={`upload-zone ${isDragOver ? 'drag-over' : ''}`}
            onDrop={handleDrop}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onClick={() => fileInputRef.current?.click()}
          >
            <input
              ref={fileInputRef}
              type="file"
              className="upload-input"
              accept={formats.map((f) => `.${f.extension}`).join(',')}
              onChange={(e) => handleFileSelect(e.target.files)}
              multiple
            />
            <div className="upload-icon">
              {isUploading ? (
                <Loader2 size={80} className="spinner" />
              ) : (
                <Upload size={80} />
              )}
            </div>
            <h3 className="upload-title">
              {isUploading ? 'Uploading...' : 'Drop files here or click to browse'}
            </h3>
            <p className="upload-subtitle">
              Supports PDF, DOCX, TXT, RTF, ODT, PNG, JPG
            </p>
            <div className="format-pills">
              {formats.map((format) => (
                <span key={format.extension} className="format-pill">
                  {format.extension}
                </span>
              ))}
            </div>
          </div>

          <div className="format-selector">
            <span className="format-label">Convert to:</span>
            <div className="select-wrapper">
              <select
                className="select"
                value={selectedFormat}
                onChange={(e) => setSelectedFormat(e.target.value)}
              >
                {availableFormats.map((ext) => {
                  const format = formats.find((f) => f.extension === ext);
                  return (
                    <option key={ext} value={ext}>
                      {format?.name || ext.toUpperCase()}
                    </option>
                  );
                })}
              </select>
              <span className="select-arrow">
                <ArrowRight size={16} style={{ transform: 'rotate(90deg)' }} />
              </span>
            </div>
            <button
              className="btn btn-primary"
              onClick={() => fileInputRef.current?.click()}
              disabled={isUploading}
            >
              <Upload size={18} />
              Select Files
            </button>
          </div>
        </section>

        <section className="conversion-section">
          <div className="section-header">
            <h2 className="section-title">
              <RefreshCw size={24} />
              Recent Conversions
            </h2>
            <button
              className="btn btn-ghost btn-icon"
              onClick={loadConversions}
              title="Refresh"
            >
              <RefreshCw size={20} />
            </button>
          </div>

          {conversions.length === 0 ? (
            <div className="empty-state">
              <FileText />
              <p>Your conversion history will appear here</p>
            </div>
          ) : (
            <div className="file-list">
              {conversions.map((conversion, index) => (
                <div
                  key={conversion.id}
                  className="file-card"
                  style={{ animationDelay: `${index * 50}ms` }}
                >
                  <div className="file-icon">
                    <FileText size={24} />
                  </div>
                  <div className="file-info">
                    <p className="file-name">{conversion.filename}</p>
                    <div className="file-meta">
                      <span className="file-format">
                        {conversion.original_format}
                      </span>
                      <ArrowRight size={14} />
                      <span className="file-format">
                        {conversion.target_format}
                      </span>
                      <span>•</span>
                      <span>{formatFileSize(conversion.file_size)}</span>
                      <span>•</span>
                      <span>{formatDate(conversion.created_at)}</span>
                    </div>
                  </div>
                  <div className="file-status">
                    {conversion.status === 'processing' && (
                      <div className="progress-bar">
                        <div
                          className="progress-fill"
                          style={{ width: `${conversion.progress}%` }}
                        />
                      </div>
                    )}
                    <span className={`status-badge ${conversion.status}`}>
                      {getStatusIcon(conversion.status)}
                      {conversion.status}
                    </span>
                    {conversion.status === 'completed' && (
                      <button
                        className="btn btn-primary btn-icon"
                        onClick={() => handleDownload(conversion)}
                        title="Download"
                      >
                        <Download size={18} />
                      </button>
                    )}
                    <button
                      className="btn btn-ghost btn-icon"
                      onClick={() => handleDelete(conversion.id)}
                      title="Delete"
                    >
                      <Trash2 size={18} />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      </main>

      <footer className="footer">
        <p>© 2026 DocuShift. All rights reserved. Built by PANKAJ</p>
        <p className="footer-tagline">Built for speed and simplicity</p>
      </footer>

      <div className="toast-container">
        {toasts.map((toast) => (
          <div key={toast.id} className={`toast ${toast.type}`}>
            <span className="toast-icon">
              {toast.type === 'success' ? (
                <CheckCircle size={20} />
              ) : (
                <XCircle size={20} />
              )}
            </span>
            <span className="toast-message">{toast.message}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export default App;
