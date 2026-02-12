import React, { useState, useEffect, useCallback } from 'react';
import { io } from 'socket.io-client';
import FileGraph from './components/FileGraph';
import './App.css';

function App() {
  const [files, setFiles] = useState([]);
  const [clusters, setClusters] = useState([]);
  const [isConnected, setIsConnected] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [selectedNode, setSelectedNode] = useState(null);
  const [stats, setStats] = useState({ totalFiles: 0, totalClusters: 0 });
  const [socket, setSocket] = useState(null);
  const [notification, setNotification] = useState(null);
  const [aiSummary, setAiSummary] = useState(null);
  const [loadingSummary, setLoadingSummary] = useState(false);

  // Initialize socket connection
  useEffect(() => {
    const newSocket = io('http://localhost:5000', {
      transports: ['websocket', 'polling'],
      reconnectionAttempts: 5,
      reconnectionDelay: 1000
    });

    newSocket.on('connect', () => {
      console.log('✅ Connected to server');
      setIsConnected(true);
      showNotification('Connected to server', 'success');
    });

    newSocket.on('disconnect', () => {
      console.log('❌ Disconnected from server');
      setIsConnected(false);
      showNotification('Disconnected from server', 'error');
    });

    newSocket.on('files_updated', (data) => {
      console.log('📊 Files updated:', data);
      
      // UPDATED: Completely replace old data with new data
      const newNodes = data.nodes || [];
      const newClusters = data.clusters || [];
      
      // Filter out clusters with 0 files
      const validClusters = newClusters.filter(cluster => cluster.file_count > 0);
      
      console.log(`📁 Updating: ${validClusters.length} clusters, ${newNodes.length} files`);
      
      // Update state with fresh data
      setFiles(newNodes);
      setClusters(validClusters);
      setStats({
        totalFiles: newNodes.length,
        totalClusters: validClusters.length
      });
      
      // Update selected node if it still exists
      if (selectedNode) {
        const updatedNode = newNodes.find(n => n.id === selectedNode.id);
        if (updatedNode) {
          // Update selected node with new cluster name if changed
          if (updatedNode.cluster !== selectedNode.cluster) {
            console.log(`🔄 Cluster renamed: ${selectedNode.cluster} → ${updatedNode.cluster}`);
            setSelectedNode(updatedNode);
          }
        } else {
          // File no longer exists, close details
          setSelectedNode(null);
          setAiSummary(null);
        }
      }
      
      setIsProcessing(false);
    });

    setSocket(newSocket);

    return () => newSocket.close();
  }, [selectedNode]); // Add selectedNode as dependency

  const showNotification = (message, type = 'info') => {
    setNotification({ message, type });
    setTimeout(() => setNotification(null), 3000);
  };

  const handleRefresh = useCallback(async () => {
    setIsProcessing(true);
    showNotification('Processing files...', 'info');
    
    try {
      const response = await fetch('http://localhost:5000/api/refresh', {
        method: 'POST',
      });
      
      if (!response.ok) {
        throw new Error('Failed to refresh');
      }
    } catch (error) {
      console.error('❌ Refresh error:', error);
      setIsProcessing(false);
      showNotification('Failed to refresh files', 'error');
    }
  }, []);

  const fetchAISummary = useCallback(async (filepath) => {
    setLoadingSummary(true);
    setAiSummary(null);
    
    try {
      const response = await fetch('http://localhost:5000/api/file-summary', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filepath })
      });
      
      if (response.ok) {
        const data = await response.json();
        setAiSummary({
          summary: data.summary,
          preview: data.preview,
          contentLength: data.content_length
        });
        showNotification('AI summary generated!', 'success');
      } else {
        throw new Error('Failed to generate summary');
      }
    } catch (error) {
      console.error('❌ Summary error:', error);
      showNotification('Failed to generate AI summary', 'error');
      setAiSummary({
        summary: 'Unable to generate AI summary at this time.',
        preview: '',
        contentLength: 0
      });
    } finally {
      setLoadingSummary(false);
    }
  }, []);

  const handleNodeClick = useCallback((node) => {
    setSelectedNode(node);
    setAiSummary(null);
    fetchAISummary(node.filepath);
  }, [fetchAISummary]);

  const handleOpenFile = useCallback(async (filepath) => {
    try {
      const response = await fetch('http://localhost:5000/api/open-file', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filepath })
      });
      
      if (response.ok) {
        showNotification('Opening file...', 'success');
      } else {
        throw new Error('Failed to open file');
      }
    } catch (error) {
      console.error('❌ Open file error:', error);
      showNotification('Failed to open file', 'error');
    }
  }, []);

  const handleCloseDetails = useCallback(() => {
    setSelectedNode(null);
    setAiSummary(null);
  }, []);

  return (
    <div className="app">
      {/* Header */}
      <header className="app-header">
        <div className="header-left">
          <div className="logo">
            <div className="logo-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z" />
                <circle cx="12" cy="13" r="3" />
              </svg>
            </div>
            <div className="logo-text">
              <h1>VibeCode</h1>
              <p>Intelligent File Clustering</p>
            </div>
          </div>
        </div>

        <div className="header-center">
          <div className="stats-container">
            <div className="stat-item">
              <div className="stat-icon files">📄</div>
              <div className="stat-content">
                <div className="stat-label">Files</div>
                <div className="stat-value">{stats.totalFiles}</div>
              </div>
            </div>
            <div className="stat-divider"></div>
            <div className="stat-item">
              <div className="stat-icon clusters">📁</div>
              <div className="stat-content">
                <div className="stat-label">Clusters</div>
                <div className="stat-value">{stats.totalClusters}</div>
              </div>
            </div>
          </div>
        </div>

        <div className="header-right">
          <div className={`connection-status ${isConnected ? 'connected' : 'disconnected'}`}>
            <div className="status-dot"></div>
            <span>{isConnected ? 'Connected' : 'Disconnected'}</span>
          </div>
          <button 
            className={`refresh-btn ${isProcessing ? 'processing' : ''}`}
            onClick={handleRefresh}
            disabled={isProcessing || !isConnected}
          >
            <svg className="refresh-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M1 4v6h6M23 20v-6h-6" />
              <path d="M20.49 9A9 9 0 005.64 5.64L1 10m22 4l-4.64 4.36A9 9 0 014.51 15" />
            </svg>
            {isProcessing ? 'Processing...' : 'Refresh'}
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="app-main">
        <div className="graph-container">
          <FileGraph
            nodes={files}
            clusters={clusters}
            onNodeClick={handleNodeClick}
            selectedNode={selectedNode}
          />
          
          {files.length === 0 && (
            <div className="empty-state">
              <div className="empty-icon">📂</div>
              <h2>No Files Yet</h2>
              <p>Add files to your monitored folder to see them here</p>
              <div className="empty-hint">
                Files will be automatically clustered by content similarity
              </div>
            </div>
          )}
        </div>

        {/* File Details Sidebar with Timestamps */}
        {selectedNode && (
          <div className="file-details-overlay" onClick={handleCloseDetails}>
            <div className="file-details" onClick={(e) => e.stopPropagation()}>
              <div className="details-header">
                <h2>File Details</h2>
                <button className="close-btn" onClick={handleCloseDetails}>
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <line x1="18" y1="6" x2="6" y2="18" />
                    <line x1="6" y1="6" x2="18" y2="18" />
                  </svg>
                </button>
              </div>

              <div className="details-content">
                <div className="detail-section">
                  <div className="detail-icon">📄</div>
                  <div className="detail-info">
                    <label>File Name</label>
                    <div className="detail-value filename">{selectedNode.name}</div>
                  </div>
                </div>

                <div className="detail-section">
                  <div className="detail-icon">📁</div>
                  <div className="detail-info">
                    <label>Cluster</label>
                    <div className="detail-value cluster-badge">{selectedNode.cluster}</div>
                  </div>
                </div>

                <div className="detail-section">
                  <div className="detail-icon">💾</div>
                  <div className="detail-info">
                    <label>Size</label>
                    <div className="detail-value">{formatFileSize(selectedNode.size)}</div>
                  </div>
                </div>

                {/* Creation Time */}
                {selectedNode.created && (
                  <div className="detail-section">
                    <div className="detail-icon">🕐</div>
                    <div className="detail-info">
                      <label>Created</label>
                      <div className="detail-value timestamp">
                        {formatDateTime(selectedNode.created)}
                      </div>
                    </div>
                  </div>
                )}

                {/* Last Modified Time */}
                {selectedNode.modified && (
                  <div className="detail-section">
                    <div className="detail-icon">✏️</div>
                    <div className="detail-info">
                      <label>Last Modified</label>
                      <div className="detail-value timestamp">
                        {formatDateTime(selectedNode.modified)}
                        <span className="time-ago">{getTimeAgo(selectedNode.modified)}</span>
                      </div>
                    </div>
                  </div>
                )}

                {/* AI Summary Section */}
                <div className="detail-section ai-summary-section">
                  <div className="detail-icon">🤖</div>
                  <div className="detail-info">
                    <label>AI Summary</label>
                    {loadingSummary ? (
                      <div className="summary-loading">
                        <div className="loading-spinner"></div>
                        <span>Generating AI summary...</span>
                      </div>
                    ) : aiSummary ? (
                      <div className="detail-value summary-text ai-summary">
                        {aiSummary.summary}
                      </div>
                    ) : (
                      <div className="detail-value summary-text">
                        Click to load AI summary
                      </div>
                    )}
                  </div>
                </div>

                {/* Content Preview Section */}
                {aiSummary && aiSummary.preview && (
                  <div className="detail-section preview-section">
                    <div className="detail-icon">👁️</div>
                    <div className="detail-info">
                      <label>Content Preview</label>
                      <div className="detail-value preview-text">
                        {aiSummary.preview}
                      </div>
                    </div>
                  </div>
                )}

                <div className="detail-section path">
                  <div className="detail-icon">🔗</div>
                  <div className="detail-info">
                    <label>Path</label>
                    <div className="detail-value path-text">{selectedNode.filepath}</div>
                  </div>
                </div>
              </div>

              <div className="details-footer">
                <button 
                  className="open-file-btn"
                  onClick={() => handleOpenFile(selectedNode.filepath)}
                >
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M18 13v6a2 2 0 01-2 2H5a2 2 0 01-2-2V8a2 2 0 012-2h6" />
                    <polyline points="15 3 21 3 21 9" />
                    <line x1="10" y1="14" x2="21" y2="3" />
                  </svg>
                  Open File
                </button>
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Notifications */}
      {notification && (
        <div className={`notification ${notification.type}`}>
          <div className="notification-icon">
            {notification.type === 'success' && '✓'}
            {notification.type === 'error' && '✕'}
            {notification.type === 'info' && 'ℹ'}
          </div>
          <div className="notification-message">{notification.message}</div>
        </div>
      )}

      {/* Processing Overlay */}
      {isProcessing && (
        <div className="processing-overlay">
          <div className="processing-spinner">
            <div className="spinner-ring"></div>
            <div className="spinner-ring"></div>
            <div className="spinner-ring"></div>
          </div>
          <p>Clustering files...</p>
        </div>
      )}
    </div>
  );
}

function formatFileSize(bytes) {
  if (!bytes) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return `${(bytes / Math.pow(k, i)).toFixed(2)} ${sizes[i]}`;
}

function formatDateTime(timestamp) {
  if (!timestamp) return 'Unknown';
  
  const date = new Date(timestamp * 1000);
  
  const options = {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: true
  };
  
  return date.toLocaleString('en-US', options);
}

function getTimeAgo(timestamp) {
  if (!timestamp) return '';
  
  const now = Date.now();
  const diff = now - (timestamp * 1000);
  const seconds = Math.floor(diff / 1000);
  const minutes = Math.floor(seconds / 60);
  const hours = Math.floor(minutes / 60);
  const days = Math.floor(hours / 24);
  
  if (days > 0) {
    return `(${days} day${days > 1 ? 's' : ''} ago)`;
  } else if (hours > 0) {
    return `(${hours} hour${hours > 1 ? 's' : ''} ago)`;
  } else if (minutes > 0) {
    return `(${minutes} minute${minutes > 1 ? 's' : ''} ago)`;
  } else {
    return '(just now)';
  }
}

export default App;