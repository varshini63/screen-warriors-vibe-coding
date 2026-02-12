"""
Folder Sync Module
Detects manual folder renames and syncs them with the clustering system
"""

import os
from pathlib import Path
from config import ROOT_FOLDER

class FolderSyncManager:
    """Manages synchronization between file system folder names and cluster names"""
    
    def __init__(self):
        self.folder_mapping = {}  # Maps old cluster names to current folder names
    
    def get_cluster_folders_from_filesystem(self):
        """
        Scan the root folder and get all current cluster folder names
        Returns: dict of {folder_name: [list of files in folder]}
        """
        cluster_folders = {}
        
        try:
            for item in os.listdir(ROOT_FOLDER):
                item_path = os.path.join(ROOT_FOLDER, item)
                
                # Check if it's a cluster folder (starts with [ and ends with ])
                if os.path.isdir(item_path) and item.startswith('[') and item.endswith(']'):
                    # Extract cluster name (remove brackets)
                    folder_name = item[1:-1]  # Remove [ and ]
                    
                    # Get files in this folder
                    files = []
                    for file_item in os.listdir(item_path):
                        file_path = os.path.join(item_path, file_item)
                        if os.path.isfile(file_path):
                            files.append(file_path)
                    
                    cluster_folders[folder_name] = files
            
        except Exception as e:
            print(f"Error scanning cluster folders: {e}")
        
        return cluster_folders
    
    def sync_clusters_with_filesystem(self, current_clusters):
        """
        Sync the in-memory cluster data with actual folder names on disk
        
        Args:
            current_clusters: dict of {cluster_name: [files]}
        
        Returns:
            Updated clusters dict with synced folder names
        """
        print("\n🔄 Syncing cluster names with file system...")
        
        # Get actual folders from file system
        fs_folders = self.get_cluster_folders_from_filesystem()
        
        if not fs_folders:
            print("  ℹ️  No cluster folders found on file system")
            return current_clusters
        
        print(f"  📁 Found {len(fs_folders)} cluster folders on disk")
        
        # Build a file-to-folder mapping from filesystem
        file_to_fs_folder = {}
        for folder_name, files in fs_folders.items():
            for file_path in files:
                file_to_fs_folder[file_path] = folder_name
        
        # Create updated clusters based on filesystem
        updated_clusters = {}
        detected_renames = []
        
        for old_cluster_name, files in current_clusters.items():
            # Check where these files actually are on the filesystem
            actual_folders = set()
            
            for file_path in files:
                if file_path in file_to_fs_folder:
                    actual_folders.add(file_to_fs_folder[file_path])
            
            if len(actual_folders) == 1:
                # All files are in the same folder
                actual_folder_name = list(actual_folders)[0]
                
                if actual_folder_name != old_cluster_name:
                    # Folder was renamed!
                    detected_renames.append({
                        'old': old_cluster_name,
                        'new': actual_folder_name
                    })
                    print(f"  🔄 Detected rename: [{old_cluster_name}] → [{actual_folder_name}]")
                    updated_clusters[actual_folder_name] = files
                else:
                    # No change
                    updated_clusters[old_cluster_name] = files
            
            elif len(actual_folders) > 1:
                # Files are split across multiple folders - keep original name
                print(f"  ⚠️  Files from cluster [{old_cluster_name}] are split across folders")
                updated_clusters[old_cluster_name] = files
            
            else:
                # Files not found in any folder - keep original
                updated_clusters[old_cluster_name] = files
        
        # Add any new folders that weren't in the original clusters
        for fs_folder_name, fs_files in fs_folders.items():
            if fs_folder_name not in updated_clusters:
                # Check if these files belong to any existing cluster
                found_in_cluster = False
                for cluster_name, cluster_files in updated_clusters.items():
                    if any(f in cluster_files for f in fs_files):
                        found_in_cluster = True
                        break
                
                if not found_in_cluster:
                    # New folder created manually
                    print(f"  ✨ Detected new manually created folder: [{fs_folder_name}]")
                    updated_clusters[fs_folder_name] = fs_files
        
        if detected_renames:
            print(f"\n  ✅ Synced {len(detected_renames)} folder rename(s)")
        else:
            print("  ✅ All folder names in sync")
        
        return updated_clusters
    
    def get_folder_name_from_path(self, filepath):
        """Extract the cluster folder name from a file path"""
        if not os.path.exists(filepath):
            return None
        
        parent_dir = os.path.dirname(filepath)
        folder_name = os.path.basename(parent_dir)
        
        if folder_name.startswith('[') and folder_name.endswith(']'):
            return folder_name[1:-1]  # Remove brackets
        
        return None