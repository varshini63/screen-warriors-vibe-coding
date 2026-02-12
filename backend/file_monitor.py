import os
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
from config import ROOT_FOLDER, SUPPORTED_EXTENSIONS

class FileMonitor(FileSystemEventHandler):
    def __init__(self, callback):
        self.callback = callback
        self.last_event = {}
        self.debounce_seconds = 2  # Wait 2 seconds between events for same file
        
    def _should_process(self, filepath):
        """Check if file should be processed"""
        ext = os.path.splitext(filepath)[1].lower()
        
        # Check if supported extension
        if ext not in SUPPORTED_EXTENSIONS:
            return False
        
        # Accept files in root OR in cluster folders
        parent_dir = os.path.basename(os.path.dirname(filepath))
        
        # Accept if in root directory
        if os.path.dirname(filepath) == ROOT_FOLDER:
            return True
        
        # Accept if in cluster folder
        if parent_dir.startswith('[') and parent_dir.endswith(']'):
            return True
        
        return False
    
    def _is_debounced(self, filepath, event_type):
        """Check if this event should be debounced (ignored due to recent similar event)"""
        current_time = time.time()
        event_key = f"{filepath}_{event_type}"
        
        # Check if we recently processed this exact event
        if event_key in self.last_event:
            time_diff = current_time - self.last_event[event_key]
            if time_diff < self.debounce_seconds:
                # Too soon, debounce this event
                return True
        
        # Update last event time
        self.last_event[event_key] = current_time
        
        # Clean up old entries (older than 10 seconds)
        keys_to_remove = []
        for key, timestamp in self.last_event.items():
            if current_time - timestamp > 10:
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self.last_event[key]
        
        return False
    
    def on_created(self, event):
        """Handle file creation events"""
        if event.is_directory:
            return
        
        if self._should_process(event.src_path):
            if not self._is_debounced(event.src_path, 'created'):
                print(f"📄 New file detected: {os.path.basename(event.src_path)}")
                time.sleep(1)  # Wait for file to be fully written
                self.callback('created', event.src_path)
    
    def on_modified(self, event):
        """Handle file modification events"""
        if event.is_directory:
            return
        
        if self._should_process(event.src_path):
            # Use debouncing to prevent multiple rapid events
            if not self._is_debounced(event.src_path, 'modified'):
                print(f"✏️  File modified: {os.path.basename(event.src_path)}")
                time.sleep(1)  # Wait for file to be fully saved
                self.callback('modified', event.src_path)
    
    def on_deleted(self, event):
        """Handle file deletion events"""
        if event.is_directory:
            return
        
        if self._should_process(event.src_path):
            print(f"🗑️  File deleted: {os.path.basename(event.src_path)}")
            self.callback('deleted', event.src_path)

def start_monitoring(callback, root_folder=ROOT_FOLDER):
    """Start monitoring the root folder and cluster subfolders recursively"""
    event_handler = FileMonitor(callback)
    observer = Observer()
    observer.schedule(event_handler, root_folder, recursive=True)  # Recursive monitoring
    observer.start()
    print(f"👁️  Monitoring folder: {root_folder} (recursive)")
    print(f"📝 Watching for: file creations, modifications, and deletions")
    return observer