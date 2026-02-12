import React, { useState, useEffect } from 'react';
import './FileNode.css';

const FileNode = ({ node, onClick, onMouseEnter, onMouseLeave, isSelected, isInSelectedCluster }) => {
  const [position, setPosition] = useState({ x: node.x, y: node.y });
  const [isAnimating, setIsAnimating] = useState(true);

  // Smooth position animation
  useEffect(() => {
    setIsAnimating(true);
    const startX = position.x;
    const startY = position.y;
    const targetX = node.x;
    const targetY = node.y;
    const duration = 500; // ms
    const startTime = Date.now();

    const animate = () => {
      const elapsed = Date.now() - startTime;
      const progress = Math.min(elapsed / duration, 1);

      // Ease out cubic
      const eased = 1 - Math.pow(1 - progress, 3);

      setPosition({
        x: startX + (targetX - startX) * eased,
        y: startY + (targetY - startY) * eased,
      });

      if (progress < 1) {
        requestAnimationFrame(animate);
      } else {
        setIsAnimating(false);
      }
    };

    animate();
  }, [node.x, node.y]);

  // Get file icon based on extension
  const getFileIcon = () => {
    const extension = node.name.split('.').pop().toLowerCase();
    
    const icons = {
      pdf: '📕',
      txt: '📄',
      doc: '📘',
      docx: '📘',
      xls: '📗',
      xlsx: '📗',
      ppt: '📙',
      pptx: '📙',
      jpg: '🖼️',
      jpeg: '🖼️',
      png: '🖼️',
      gif: '🖼️',
      zip: '🗜️',
      rar: '🗜️',
      mp3: '🎵',
      mp4: '🎬',
      avi: '🎬',
      default: '📄'
    };

    return icons[extension] || icons.default;
  };

  // Get cluster color
  const getClusterColor = () => {
    const colors = {
      0: '#6366f1',
      1: '#ec4899',
      2: '#10b981',
      3: '#f59e0b',
      4: '#3b82f6',
      5: '#8b5cf6',
    };

    // Simple hash function to assign consistent colors
    const hash = node.cluster.split('').reduce((acc, char) => acc + char.charCodeAt(0), 0);
    return colors[hash % 6];
  };

  const clusterColor = getClusterColor();

  return (
    <div
      className={`file-node ${isSelected ? 'selected' : ''} ${isInSelectedCluster ? 'in-selected-cluster' : ''} ${isAnimating ? 'animating' : ''}`}
      style={{
        left: `${position.x}px`,
        top: `${position.y}px`,
        '--cluster-color': clusterColor,
      }}
      onClick={onClick}
      onMouseEnter={onMouseEnter}
      onMouseLeave={onMouseLeave}
    >
      <div className="node-inner">
        <div className="node-icon">{getFileIcon()}</div>
        <div className="node-glow"></div>
        
        {isSelected && (
          <div className="node-ring selected-ring"></div>
        )}
        
        {isInSelectedCluster && !isSelected && (
          <div className="node-ring cluster-ring"></div>
        )}
      </div>
      
      <div className="node-label">
        <div className="label-text">{node.name}</div>
        {node.size && (
          <div className="label-size">{formatFileSize(node.size)}</div>
        )}
      </div>

      {/* Tooltip on hover */}
      <div className="node-tooltip">
        <div className="tooltip-header">
          <span className="tooltip-icon">{getFileIcon()}</span>
          <span className="tooltip-name">{node.name}</span>
        </div>
        {node.summary && (
          <div className="tooltip-summary">{node.summary}</div>
        )}
        <div className="tooltip-footer">
          <span className="tooltip-cluster">📁 {node.cluster}</span>
          {node.size && (
            <span className="tooltip-size">💾 {formatFileSize(node.size)}</span>
          )}
        </div>
      </div>
    </div>
  );
};

function formatFileSize(bytes) {
  if (!bytes) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return `${(bytes / Math.pow(k, i)).toFixed(1)} ${sizes[i]}`;
}

export default FileNode;