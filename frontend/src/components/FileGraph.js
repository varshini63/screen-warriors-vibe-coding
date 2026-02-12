import React, { useEffect, useRef, useState } from 'react';
import FileNode from './FileNode';
import './FileGraph.css';

const FileGraph = ({ nodes, clusters, onNodeClick, selectedNode }) => {
  const canvasRef = useRef(null);
  const containerRef = useRef(null);
  const [dimensions, setDimensions] = useState({ width: 3000, height: 3000 });
  const [hoveredCluster, setHoveredCluster] = useState(null);
  const animationRef = useRef(null);

  // Calculate required canvas size based on node positions
useEffect(() => {
  if (nodes.length === 0) return;

  const padding = 400; // Increased padding for tooltips and labels
  const maxX = Math.max(...nodes.map(n => n.x), 0) + padding;
  const maxY = Math.max(...nodes.map(n => n.y), 0) + padding;
  
  setDimensions({
    width: Math.max(maxX, 3000),
    height: Math.max(maxY, 3000)
  });
}, [nodes]);

  // Draw connections and cluster backgrounds
  useEffect(() => {
    if (!canvasRef.current || clusters.length === 0) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    const { width, height } = dimensions;

    canvas.width = width;
    canvas.height = height;

    const animate = () => {
      ctx.clearRect(0, 0, width, height);

      // Draw cluster backgrounds
      clusters.forEach((cluster, index) => {
        const clusterNodes = nodes.filter(n => n.cluster === cluster.name);
        if (clusterNodes.length === 0) return;

        // Calculate cluster bounds
        const padding = 100;
        const minX = Math.min(...clusterNodes.map(n => n.x)) - padding;
        const maxX = Math.max(...clusterNodes.map(n => n.x)) + padding;
        const minY = Math.min(...clusterNodes.map(n => n.y)) - padding;
        const maxY = Math.max(...clusterNodes.map(n => n.y)) + padding;

        // Gradient colors for clusters
        const colors = [
          ['#6366f1', '#8b5cf6'],
          ['#ec4899', '#f43f5e'],
          ['#10b981', '#14b8a6'],
          ['#f59e0b', '#f97316'],
          ['#3b82f6', '#6366f1'],
          ['#8b5cf6', '#d946ef'],
        ];

        const [color1, color2] = colors[index % colors.length];
        const isHovered = hoveredCluster === cluster.name;
        const isSelected = selectedNode && selectedNode.cluster === cluster.name;

        // Create gradient
        const gradient = ctx.createRadialGradient(
          (minX + maxX) / 2,
          (minY + maxY) / 2,
          0,
          (minX + maxX) / 2,
          (minY + maxY) / 2,
          Math.max(maxX - minX, maxY - minY) / 2
        );

        const opacity = isHovered || isSelected ? 0.15 : 0.08;
        gradient.addColorStop(0, `${color1}${Math.round(opacity * 255).toString(16).padStart(2, '0')}`);
        gradient.addColorStop(1, `${color2}20`);

        // Draw cluster background
        ctx.fillStyle = gradient;
        ctx.beginPath();
        const cornerRadius = 40;
        ctx.moveTo(minX + cornerRadius, minY);
        ctx.lineTo(maxX - cornerRadius, minY);
        ctx.arcTo(maxX, minY, maxX, minY + cornerRadius, cornerRadius);
        ctx.lineTo(maxX, maxY - cornerRadius);
        ctx.arcTo(maxX, maxY, maxX - cornerRadius, maxY, cornerRadius);
        ctx.lineTo(minX + cornerRadius, maxY);
        ctx.arcTo(minX, maxY, minX, maxY - cornerRadius, cornerRadius);
        ctx.lineTo(minX, minY + cornerRadius);
        ctx.arcTo(minX, minY, minX + cornerRadius, minY, cornerRadius);
        ctx.closePath();
        ctx.fill();

        // Draw cluster border
        if (isHovered || isSelected) {
          ctx.strokeStyle = `${color1}60`;
          ctx.lineWidth = 3;
          ctx.stroke();
        }

        // Draw cluster label
        ctx.fillStyle = isHovered || isSelected ? color1 : `${color1}aa`;
        ctx.font = `600 ${isHovered || isSelected ? '18px' : '16px'} -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif`;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'top';
        
        const labelText = `[${cluster.name}]`;
        const labelY = minY - 50;
        
        // Draw label background
        const metrics = ctx.measureText(labelText);
        const labelPadding = 14;
        const labelWidth = metrics.width + labelPadding * 2;
        const labelHeight = 32;
        
        ctx.fillStyle = `${color1}25`;
        ctx.beginPath();
        ctx.roundRect((minX + maxX) / 2 - labelWidth / 2, labelY - 8, labelWidth, labelHeight, 10);
        ctx.fill();
        
        // Draw label text
        ctx.fillStyle = color1;
        ctx.fillText(labelText, (minX + maxX) / 2, labelY);

        // Draw file count badge
        ctx.font = '500 12px -apple-system, BlinkMacSystemFont, sans-serif';
        const countText = `${clusterNodes.length} file${clusterNodes.length !== 1 ? 's' : ''}`;
        ctx.fillStyle = `${color1}cc`;
        ctx.fillText(countText, (minX + maxX) / 2, labelY + 20);
      });

      // Draw connections between nodes in the same cluster
      ctx.lineWidth = 1.5;
      clusters.forEach((cluster, index) => {
        const clusterNodes = nodes.filter(n => n.cluster === cluster.name);
        const colors = [
          '#6366f1', '#ec4899', '#10b981', '#f59e0b', '#3b82f6', '#8b5cf6'
        ];
        const color = colors[index % colors.length];

        for (let i = 0; i < clusterNodes.length; i++) {
          for (let j = i + 1; j < clusterNodes.length; j++) {
            const node1 = clusterNodes[i];
            const node2 = clusterNodes[j];

            ctx.beginPath();
            ctx.moveTo(node1.x, node1.y);
            ctx.lineTo(node2.x, node2.y);
            ctx.strokeStyle = `${color}18`;
            ctx.stroke();
          }
        }
      });

      animationRef.current = requestAnimationFrame(animate);
    };

    animate();

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [clusters, nodes, dimensions, hoveredCluster, selectedNode]);

  const handleNodeMouseEnter = (node) => {
    setHoveredCluster(node.cluster);
  };

  const handleNodeMouseLeave = () => {
    setHoveredCluster(null);
  };

  return (
    <div className="file-graph" ref={containerRef}>
      <div 
        className="graph-canvas-container" 
        style={{ 
          width: `${dimensions.width}px`, 
          height: `${dimensions.height}px`,
          position: 'relative'
        }}
      >
        <canvas ref={canvasRef} className="graph-canvas" />
        <div className="graph-nodes">
          {nodes.map((node) => (
            <FileNode
              key={node.id}
              node={node}
              onClick={() => onNodeClick(node)}
              onMouseEnter={() => handleNodeMouseEnter(node)}
              onMouseLeave={handleNodeMouseLeave}
              isSelected={selectedNode && selectedNode.id === node.id}
              isInSelectedCluster={selectedNode && selectedNode.cluster === node.cluster}
            />
          ))}
        </div>
      </div>

      {/* Cluster Info Panel */}
      {clusters.length > 0 && (
        <div className="cluster-legend">
          <div className="legend-title">Clusters</div>
          <div className="legend-items">
            {clusters.map((cluster, index) => {
              const colors = [
                '#6366f1', '#ec4899', '#10b981', '#f59e0b', '#3b82f6', '#8b5cf6'
              ];
              const color = colors[index % colors.length];
              const clusterNodes = nodes.filter(n => n.cluster === cluster.name);

              return (
                <div
                  key={cluster.id}
                  className={`legend-item ${hoveredCluster === cluster.name ? 'active' : ''}`}
                  onMouseEnter={() => setHoveredCluster(cluster.name)}
                  onMouseLeave={() => setHoveredCluster(null)}
                >
                  <div className="legend-color" style={{ background: color }}></div>
                  <div className="legend-info">
                    <div className="legend-name">{cluster.name}</div>
                    <div className="legend-count">{clusterNodes.length} files</div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};

export default FileGraph;