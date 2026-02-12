from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import os
from pathlib import Path
import threading
import time
import numpy as np

from config import ROOT_FOLDER, FLASK_PORT, SUPPORTED_EXTENSIONS
from file_monitor import start_monitoring
from semantic_processor import SemanticProcessor
from clustering_engine import ClusteringEngine
from ai_summary_service import AISummaryService

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Global instances
processor = SemanticProcessor()
clusterer = ClusteringEngine()
ai_summarizer = AISummaryService()
file_embeddings = {}
processing_lock = threading.Lock()
last_process_time = 0
process_delay = 3

def get_all_files_in_root():
    """Get all supported files in root folder AND existing cluster folders"""
    files = []
    try:
        for item in os.listdir(ROOT_FOLDER):
            filepath = os.path.join(ROOT_FOLDER, item)
            if os.path.isfile(filepath):
                ext = os.path.splitext(filepath)[1].lower()
                if ext in SUPPORTED_EXTENSIONS:
                    files.append(filepath)
        
        for item in os.listdir(ROOT_FOLDER):
            folderpath = os.path.join(ROOT_FOLDER, item)
            if os.path.isdir(folderpath) and item.startswith('[') and item.endswith(']'):
                for subitem in os.listdir(folderpath):
                    subfilepath = os.path.join(folderpath, subitem)
                    if os.path.isfile(subfilepath):
                        ext = os.path.splitext(subfilepath)[1].lower()
                        if ext in SUPPORTED_EXTENSIONS:
                            files.append(subfilepath)
    except Exception as e:
        print(f"Error listing files: {e}")
    return files

def delayed_process():
    """Wait a bit before processing to collect multiple files"""
    global last_process_time
    time.sleep(process_delay)
    
    if time.time() - last_process_time >= process_delay:
        process_and_cluster()

def process_and_cluster():
    """Process all files (including those in existing clusters) and perform clustering"""
    with processing_lock:
        print("\n" + "="*60)
        print("PROCESSING AND CLUSTERING FILES")
        print("="*60)
        
        files = get_all_files_in_root()
        
        if not files:
            print("No files found in root folder")
            file_embeddings.clear()
            socketio.emit('files_updated', {'nodes': [], 'clusters': []})
            return
        
        print(f"Found {len(files)} total files to process:")
        for f in files:
            parent = os.path.basename(os.path.dirname(f))
            location = f"in [{parent}]" if parent.startswith('[') else "in root"
            print(f"  - {os.path.basename(f)} ({location})")
        
        file_embeddings.clear()
        embeddings = processor.generate_embeddings_batch(files)
        file_embeddings.update(embeddings)
        
        print(f"\n✅ Generated embeddings for {len(file_embeddings)} files")
        
        if len(file_embeddings) >= 2:
            clusters = clusterer.cluster_files(file_embeddings)
            organized = clusterer.organize_filesystem(ROOT_FOLDER)
            
            # Sync folder names from filesystem (in case user renamed them)
            clusterer.sync_with_filesystem()
            
            socketio.emit('files_updated', get_file_graph_data())
            
            print("\n" + "="*60)
            print("CLUSTERING COMPLETE!")
            print("="*60 + "\n")
        else:
            print("Not enough files to cluster")
            socketio.emit('files_updated', get_file_graph_data())

def sync_folder_names():
    """Periodically sync cluster folder names from file system"""
    def sync_loop():
        while True:
            time.sleep(5)  # Check every 5 seconds
            
            with processing_lock:
                if clusterer.clusters:
                    changed = clusterer.sync_with_filesystem()
                    
                    if changed:
                        print("  📡 Broadcasting folder name changes to clients...")
                        socketio.emit('files_updated', get_file_graph_data())
    
    sync_thread = threading.Thread(target=sync_loop, daemon=True)
    sync_thread.start()
    print("✅ Folder name sync service started (checking every 5 seconds)")

def file_event_callback(event_type, filepath):
    """Handle file system events"""
    global last_process_time
    print(f"File event: {event_type} - {os.path.basename(filepath)}")
    
    last_process_time = time.time()
    threading.Thread(target=delayed_process, daemon=True).start()

def calculate_cluster_radius(num_files):
    """Calculate the radius needed for a cluster based on number of files"""
    base_radius = 130
    file_spacing = 10
    return base_radius + (num_files * file_spacing)

def get_file_graph_data():
    """Generate graph data with dynamic spacing"""
    nodes = []
    clusters = []
    
    left_margin = 50
    top_margin = 150
    
    num_clusters = len(clusterer.clusters)
    if num_clusters == 0:
        return {'nodes': [], 'clusters': []}
    
    cluster_info = []
    for cluster_name, filepaths in clusterer.clusters.items():
        existing_files = [fp for fp in filepaths if os.path.exists(fp)]
        radius = calculate_cluster_radius(len(existing_files))
        cluster_info.append({
            'name': cluster_name,
            'files': existing_files,
            'radius': radius
        })
    
    cluster_info.sort(key=lambda x: x['radius'], reverse=True)
    
    cols = min(3, num_clusters)
    rows = int(np.ceil(num_clusters / cols))
    
    row_heights = []
    for row_idx in range(rows):
        row_start = row_idx * cols
        row_end = min(row_start + cols, num_clusters)
        row_clusters = cluster_info[row_start:row_end]
        max_radius_in_row = max([c['radius'] for c in row_clusters])
        row_heights.append(max_radius_in_row * 2 + 200 + 100)
    
    col_widths = []
    for col_idx in range(cols):
        col_clusters = [cluster_info[i] for i in range(col_idx, num_clusters, cols)]
        if col_clusters:
            max_radius_in_col = max([c['radius'] for c in col_clusters])
            col_widths.append(max_radius_in_col * 2 + 200)
        else:
            col_widths.append(400)
    
    start_x = left_margin + 300
    start_y = top_margin + 250
    
    current_y = start_y
    
    for row_idx in range(rows):
        current_x = start_x
        row_start = row_idx * cols
        row_end = min(row_start + cols, num_clusters)
        
        for col_idx, cluster_idx in enumerate(range(row_start, row_end)):
            cluster = cluster_info[cluster_idx]
            cluster_name = cluster['name']
            existing_files = cluster['files']
            radius = cluster['radius']
            
            cluster_x = current_x + col_widths[col_idx] // 2
            cluster_y = current_y + row_heights[row_idx] // 2
            
            clusters.append({
                'id': cluster_name,
                'name': cluster_name,
                'file_count': len(existing_files),
                'x': cluster_x,
                'y': cluster_y
            })
            
            num_files = len(existing_files)
            
            for file_idx, filepath in enumerate(existing_files):
                if num_files == 1:
                    file_x = cluster_x
                    file_y = cluster_y
                elif num_files == 2:
                    offset = 90
                    file_x = cluster_x + (offset if file_idx == 0 else -offset)
                    file_y = cluster_y
                elif num_files == 3:
                    angle = (2 * np.pi * file_idx) / 3 - (np.pi / 2)
                    file_x = cluster_x + radius * np.cos(angle)
                    file_y = cluster_y + radius * np.sin(angle)
                else:
                    angle = (2 * np.pi * file_idx) / num_files - (np.pi / 2)
                    file_x = cluster_x + radius * np.cos(angle)
                    file_y = cluster_y + radius * np.sin(angle)
                
                try:
                    stat_info = os.stat(filepath)
                    created_time = stat_info.st_ctime
                    modified_time = stat_info.st_mtime
                except Exception as e:
                    created_time = None
                    modified_time = None
                
                nodes.append({
                    'id': filepath,
                    'name': os.path.basename(filepath),
                    'filepath': filepath,
                    'cluster': cluster_name,
                    'summary': processor.get_file_summary(filepath),
                    'x': file_x,
                    'y': file_y,
                    'size': os.path.getsize(filepath),
                    'created': created_time,
                    'modified': modified_time
                })
            
            current_x += col_widths[col_idx]
        
        current_y += row_heights[row_idx]
    
    return {
        'nodes': nodes,
        'clusters': clusters
    }

@app.route('/api/files', methods=['GET'])
def get_files():
    """Get all files and clusters"""
    return jsonify(get_file_graph_data())

@app.route('/api/refresh', methods=['POST'])
def refresh():
    """Manually trigger refresh"""
    threading.Thread(target=process_and_cluster).start()
    return jsonify({'status': 'processing'})

@app.route('/api/open-file', methods=['POST'])
def open_file():
    """Open file in default application"""
    data = request.json
    filepath = data.get('filepath')
    
    if filepath and os.path.exists(filepath):
        try:
            os.startfile(filepath)
        except AttributeError:
            os.system(f'xdg-open "{filepath}"')
        return jsonify({'status': 'opened'})
    
    return jsonify({'status': 'error', 'message': 'File not found'}), 404

@app.route('/api/file-summary', methods=['POST'])
def get_file_summary():
    """Get AI-generated summary for a file"""
    data = request.json
    filepath = data.get('filepath')
    
    if not filepath or not os.path.exists(filepath):
        return jsonify({'status': 'error', 'message': 'File not found'}), 404
    
    try:
        content = processor.read_file_content(filepath)
        
        if not content:
            return jsonify({
                'status': 'error',
                'message': 'Unable to read file content'
            }), 400
        
        filename = os.path.basename(filepath)
        result = ai_summarizer.generate_summary(content, filename)
        
        return jsonify({
            'status': 'success',
            'filepath': filepath,
            'filename': filename,
            'summary': result['summary'],
            'preview': result['preview'],
            'content_length': len(content)
        })
        
    except Exception as e:
        print(f"❌ Error generating summary: {e}")
        return jsonify({
            'status': 'error',
            'message': f'Error generating summary: {str(e)}'
        }), 500

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('files_updated', get_file_graph_data())

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

def initial_processing():
    """Process existing files on startup"""
    time.sleep(2)
    process_and_cluster()

if __name__ == '__main__':
    Path(ROOT_FOLDER).mkdir(parents=True, exist_ok=True)
    observer = start_monitoring(file_event_callback, ROOT_FOLDER)
    threading.Thread(target=initial_processing, daemon=True).start()
    
    # Start folder name sync service
    sync_folder_names()
    
    print(f"🚀 Server starting on http://localhost:{FLASK_PORT}")
    print(f"👁️  Monitoring folder: {ROOT_FOLDER}")
    print(f"📅 Timestamp tracking: ENABLED")
    print(f"🔄 Folder sync: ENABLED (checking every 5 seconds)")
    socketio.run(app, host='0.0.0.0', port=FLASK_PORT, debug=False)