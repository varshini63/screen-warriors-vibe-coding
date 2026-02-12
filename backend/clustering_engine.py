import numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics.pairwise import cosine_similarity
from collections import defaultdict, Counter
import os
from pathlib import Path
from config import ROOT_FOLDER, MIN_CLUSTER_SIZE, SIMILARITY_THRESHOLD
from folder_sync import FolderSyncManager

class ClusteringEngine:
    def __init__(self):
        self.clusters = {}
        self.file_to_cluster = {}
        self.file_modification_times = {}
        self.folder_sync = FolderSyncManager()  # NEW: Add folder sync manager
        
    def cluster_files(self, file_embeddings):
        """
        Cluster files based on TF-IDF embeddings with automatic topic discovery
        NO PREDEFINED CATEGORIES - learns from actual content
        """
        if len(file_embeddings) < MIN_CLUSTER_SIZE:
            return self._create_single_cluster(file_embeddings)
        
        filepaths = list(file_embeddings.keys())
        embeddings = np.array([file_embeddings[fp] for fp in filepaths])
        
        print(f"\n🔍 Clustering {len(filepaths)} files...")
        
        # Update modification times tracking
        self._update_modification_times(filepaths)
        
        # Calculate similarity matrix
        similarity_matrix = cosine_similarity(embeddings)
        
        # Print similarity scores for analysis
        print("\n📊 Similarity Matrix:")
        similarity_scores = []
        for i, fp1 in enumerate(filepaths):
            for j, fp2 in enumerate(filepaths):
                if i < j:
                    sim = similarity_matrix[i][j]
                    similarity_scores.append(sim)
                    status = "✓ SIMILAR" if sim >= SIMILARITY_THRESHOLD else ""
                    print(f"  {os.path.basename(fp1)} ↔ {os.path.basename(fp2)}: {sim:.3f} {status}")
        
        # Adaptive threshold based on data distribution
        if similarity_scores:
            avg_sim = np.mean(similarity_scores)
            median_sim = np.median(similarity_scores)
            std_sim = np.std(similarity_scores)
            max_sim = np.max(similarity_scores)
            
            print(f"\n📈 Similarity Statistics:")
            print(f"  Average: {avg_sim:.3f}")
            print(f"  Median: {median_sim:.3f}")
            print(f"  Std Dev: {std_sim:.3f}")
            print(f"  Max: {max_sim:.3f}")
            
            # Dynamic threshold calculation
            if max_sim < 0.2:
                # Very different documents - use aggressive clustering
                dynamic_threshold = max(0.05, avg_sim * 0.5)
                print(f"  📌 Low similarities detected - using aggressive threshold")
            elif avg_sim < 0.15:
                # Somewhat different - moderate clustering
                dynamic_threshold = max(0.08, median_sim * 0.7)
                print(f"  📌 Moderate similarities - using adaptive threshold")
            else:
                # Good similarities - use standard threshold
                dynamic_threshold = max(SIMILARITY_THRESHOLD, median_sim * 0.8)
                print(f"  📌 Good similarities - using standard threshold")
            
            print(f"  🎯 Final threshold: {dynamic_threshold:.3f}")
        else:
            dynamic_threshold = SIMILARITY_THRESHOLD
        
        # Convert to distance matrix
        distance_matrix = 1 - similarity_matrix
        
        # Hierarchical clustering with dynamic threshold
        try:
            clustering = AgglomerativeClustering(
                n_clusters=None,
                distance_threshold=1 - dynamic_threshold,
                metric='precomputed',
                linkage='average'  # Average linkage for balanced clusters
            )
            labels = clustering.fit_predict(distance_matrix)
            n_clusters = len(set(labels))
            
            print(f"\n🎯 Created {n_clusters} clusters (threshold: {dynamic_threshold:.3f})")
            
        except Exception as e:
            print(f"❌ Clustering error: {e}")
            return self._create_single_cluster(file_embeddings)
        
        # Organize into clusters
        cluster_to_files = defaultdict(list)
        for filepath, label in zip(filepaths, labels):
            cluster_to_files[label].append(filepath)
        
        # Generate semantic cluster names from content
        named_clusters = {}
        for cluster_id, files in cluster_to_files.items():
            cluster_name = self._generate_semantic_cluster_name(files)
            named_clusters[cluster_name] = files
            
            print(f"\n📁 Cluster '{cluster_name}':")
            for f in files:
                print(f"   • {os.path.basename(f)}")
        
        self.clusters = named_clusters
        self._update_file_to_cluster()
        
        return named_clusters
    def sync_with_filesystem(self):
        """
        Sync cluster names with manually renamed folders on the file system
        This allows users to rename folders in Windows Explorer and see the changes reflected
        """
        if not self.clusters:
            return
    
    # Use folder sync manager to detect renames
        updated_clusters = self.folder_sync.sync_clusters_with_filesystem(self.clusters)
    
    # Update our clusters
        if updated_clusters != self.clusters:
            print("  🔄 Updating cluster names from file system...")
            self.clusters = updated_clusters
            self._update_file_to_cluster()
            return True
    
        return False
    
    def _update_modification_times(self, filepaths):
        """Track file modification times to detect content changes"""
        for filepath in filepaths:
            if os.path.exists(filepath):
                mtime = os.path.getmtime(filepath)
                old_mtime = self.file_modification_times.get(filepath)
                
                if old_mtime and old_mtime != mtime:
                    print(f"  🔄 Detected content change in: {os.path.basename(filepath)}")
                
                self.file_modification_times[filepath] = mtime
    
    def _create_single_cluster(self, file_embeddings):
        """Create a single cluster for similar files"""
        filepaths = list(file_embeddings.keys())
        self._update_modification_times(filepaths)
        cluster_name = self._generate_semantic_cluster_name(filepaths)
        self.clusters = {cluster_name: filepaths}
        self._update_file_to_cluster()
        print(f"\n📁 Single cluster '{cluster_name}' with {len(filepaths)} files")
        return self.clusters
    
    def _update_file_to_cluster(self):
        """Update reverse mapping"""
        self.file_to_cluster = {}
        for cluster_name, files in self.clusters.items():
            for filepath in files:
                self.file_to_cluster[filepath] = cluster_name
    
    def _generate_semantic_cluster_name(self, filepaths):
        """
        Generate cluster name by discovering common themes from actual content
        NO PREDEFINED CATEGORIES - pure data-driven naming
        """
        if len(filepaths) == 0:
            return "empty"
        
        if len(filepaths) == 1:
            # Single file - use filename without extension
            name = os.path.splitext(os.path.basename(filepaths[0]))[0]
            return name.replace(' ', '_').replace('-', '_')[:30]
        
        # Get keywords from all files using the semantic processor
        from semantic_processor import SemanticProcessor
        temp_processor = SemanticProcessor()
        
        # Collect all keywords from all files
        all_keywords = []
        keyword_sources = defaultdict(list)  # Track which files have which keywords
        
        for filepath in filepaths:
            keywords = temp_processor.get_file_keywords(filepath)
            if keywords:
                all_keywords.extend(keywords[:10])
                for kw in keywords[:10]:
                    keyword_sources[kw].append(filepath)
        
        if not all_keywords:
            # Fallback to filename analysis
            return self._name_from_filenames(filepaths)
        
        # Find keywords that appear in multiple files (shared themes)
        keyword_counts = Counter(all_keywords)
        
        # Prioritize keywords that appear in multiple files
        shared_keywords = [
            (word, count) for word, count in keyword_counts.most_common(20)
            if count > 1 or (count == 1 and len(keyword_sources[word]) >= len(filepaths) * 0.5)
        ]
        
        if not shared_keywords:
            shared_keywords = keyword_counts.most_common(10)
        
        # Filter out generic/meaningless words
        generic_patterns = ['file', 'document', 'text', 'content', 'information']
        meaningful_keywords = [
            (word, count) for word, count in shared_keywords
            if not any(gen in word for gen in generic_patterns)
        ]
        
        if not meaningful_keywords:
            meaningful_keywords = shared_keywords
        
        # Get top keywords for naming
        if len(meaningful_keywords) >= 2:
            top1 = meaningful_keywords[0][0]
            top2 = meaningful_keywords[1][0]
            
            # Clean up multi-word features (bigrams/trigrams)
            top1_clean = top1.replace('_', ' ').split()[0] if '_' in top1 else top1
            top2_clean = top2.replace('_', ' ').split()[0] if '_' in top2 else top2
            
            # Avoid redundancy
            if top1_clean == top2_clean:
                return top1_clean[:30]
            else:
                return f"{top1_clean}_{top2_clean}"[:35]
        
        elif len(meaningful_keywords) == 1:
            keyword = meaningful_keywords[0][0]
            keyword_clean = keyword.replace('_', ' ').split()[0] if '_' in keyword else keyword
            return keyword_clean[:30]
        
        else:
            return self._name_from_filenames(filepaths)
    
    def _name_from_filenames(self, filepaths):
        """Fallback naming from filenames"""
        filenames = [os.path.splitext(os.path.basename(fp))[0].lower() for fp in filepaths]
        all_words = []
        
        for fn in filenames:
            words = fn.replace('_', ' ').replace('-', ' ').split()
            all_words.extend(words)
        
        if all_words:
            word_counts = Counter(all_words)
            most_common = word_counts.most_common(1)[0][0]
            return most_common[:30]
        
        return "documents"
    
    def organize_filesystem(self, root_folder):
        """Create cluster folders and move files intelligently"""
        organized = {}
        
        print(f"\n📂 Organizing filesystem...")
        
        # Track which cluster folders are currently active
        active_cluster_folders = set()
        
        for cluster_name, filepaths in self.clusters.items():
            cluster_folder = os.path.join(root_folder, f"[{cluster_name}]")
            active_cluster_folders.add(cluster_folder)
            
            # Create cluster folder
            Path(cluster_folder).mkdir(exist_ok=True)
            
            organized[cluster_name] = {
                'folder': cluster_folder,
                'files': []
            }
            
            # Move files to cluster folder
            for filepath in filepaths:
                if not os.path.exists(filepath):
                    continue
                
                filename = os.path.basename(filepath)
                target_path = os.path.join(cluster_folder, filename)
                current_dir = os.path.dirname(filepath)
                
                # Check if file is already in the correct cluster folder
                if current_dir == cluster_folder:
                    # Already in the right place, don't move
                    print(f"  ✓ Already in place: {filename} in [{cluster_name}]")
                    organized[cluster_name]['files'].append(filepath)
                    continue
                
                # Check if file is in a different cluster folder
                current_folder_name = os.path.basename(current_dir)
                if current_folder_name.startswith('[') and current_folder_name.endswith(']'):
                    # File is in wrong cluster folder - need to move
                    try:
                        # Check if target already exists
                        if os.path.exists(target_path):
                            # File with same name exists, try to merge or skip
                            print(f"  ⚠️  Skipping: {filename} (already exists in [{cluster_name}])")
                            organized[cluster_name]['files'].append(target_path)
                        else:
                            os.rename(filepath, target_path)
                            print(f"  🔄 Moved: {filename} from {current_folder_name} → [{cluster_name}]")
                            organized[cluster_name]['files'].append(target_path)
                    except Exception as e:
                        print(f"  ❌ Error moving {filepath}: {e}")
                        organized[cluster_name]['files'].append(filepath)
                
                # File is in root folder - move to cluster
                elif current_dir == root_folder:
                    try:
                        if os.path.exists(target_path):
                            print(f"  ⚠️  Skipping: {filename} (already exists in [{cluster_name}])")
                            organized[cluster_name]['files'].append(target_path)
                        else:
                            os.rename(filepath, target_path)
                            print(f"  ✅ Moved: {filename} from root → [{cluster_name}]")
                            organized[cluster_name]['files'].append(target_path)
                    except Exception as e:
                        print(f"  ❌ Error moving {filepath}: {e}")
                        organized[cluster_name]['files'].append(filepath)
                else:
                    # Unknown location, keep as is
                    organized[cluster_name]['files'].append(filepath)
        
        # Clean up empty cluster folders
        print(f"\n🧹 Cleaning up empty folders...")
        try:
            for item in os.listdir(root_folder):
                item_path = os.path.join(root_folder, item)
                
                # Check if it's a cluster folder
                if os.path.isdir(item_path) and item.startswith('[') and item.endswith(']'):
                    # Check if it's not in active clusters
                    if item_path not in active_cluster_folders:
                        # Check if folder is empty
                        try:
                            if not os.listdir(item_path):
                                os.rmdir(item_path)
                                print(f"  🗑️  Deleted empty folder: {item}")
                            else:
                                # Folder has files but not in active clusters - might be orphaned
                                files_in_folder = os.listdir(item_path)
                                print(f"  ⚠️  Found non-empty unused folder: {item} with {len(files_in_folder)} files")
                                print(f"      Files: {files_in_folder}")
                        except Exception as e:
                            print(f"  ❌ Error checking/deleting {item}: {e}")
        except Exception as e:
            print(f"  ❌ Error during cleanup: {e}")
        
        print(f"\n✅ Filesystem organization complete!")
        return organized