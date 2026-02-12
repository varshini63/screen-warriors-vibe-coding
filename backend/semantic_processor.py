import os
import json
import PyPDF2
import hashlib
from pathlib import Path
from config import CACHE_FILE, SUPPORTED_EXTENSIONS
import numpy as np
import re
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer

class SemanticProcessor:
    def __init__(self):
        print("Initializing semantic processor...")
        self.cache = self._load_cache()
        self.vectorizer = None
        self.file_contents = {}
        self.file_modification_times = {}  # NEW: Track file modification times
        self._load_modification_cache()    # NEW: Load modification time cache
        
    def _load_cache(self):
        if os.path.exists(CACHE_FILE):
            try:
                with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_cache(self):
        try:
            with open(CACHE_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f)
        except Exception as e:
            print(f"Cache save error: {e}")
    
    def _load_modification_cache(self):
        """NEW: Load file modification times from cache"""
        mod_cache_file = CACHE_FILE.replace('.json', '_modifications.json')
        if os.path.exists(mod_cache_file):
            try:
                with open(mod_cache_file, 'r', encoding='utf-8') as f:
                    self.file_modification_times = json.load(f)
                print(f"✅ Loaded modification cache with {len(self.file_modification_times)} file timestamps")
            except Exception as e:
                print(f"⚠️  Error loading modification cache: {e}")
                self.file_modification_times = {}
        else:
            self.file_modification_times = {}
    
    def _save_modification_cache(self):
        """NEW: Save file modification times to cache"""
        mod_cache_file = CACHE_FILE.replace('.json', '_modifications.json')
        try:
            with open(mod_cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.file_modification_times, f, indent=2)
        except Exception as e:
            print(f"⚠️  Error saving modification cache: {e}")
    
    def _has_file_changed(self, filepath):
        """NEW: Check if file has been modified since last processing"""
        if not os.path.exists(filepath):
            return False
        
        current_mtime = os.path.getmtime(filepath)
        cached_mtime = self.file_modification_times.get(filepath)
        
        if cached_mtime is None:
            # File never processed before
            return True
        
        if current_mtime != cached_mtime:
            # File has been modified
            print(f"  🔄 Content change detected: {os.path.basename(filepath)}")
            return True
        
        return False
    
    def _update_file_timestamp(self, filepath):
        """NEW: Update the modification time for a file"""
        if os.path.exists(filepath):
            self.file_modification_times[filepath] = os.path.getmtime(filepath)
            self._save_modification_cache()
    
    def _invalidate_cache_for_modified_file(self, filepath):
        """NEW: Invalidate cache entry when file is modified"""
        if filepath in self.cache:
            print(f"  🗑️  Invalidating old cache for: {os.path.basename(filepath)}")
            del self.cache[filepath]
            self._save_cache()
    
    def _get_file_hash(self, filepath):
        """Generate hash of file content"""
        try:
            with open(filepath, 'rb') as f:
                return hashlib.md5(f.read()).hexdigest()
        except:
            return None
    
    def read_txt(self, filepath):
        """Read text file content"""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                return content[:20000]
        except Exception as e:
            print(f"Error reading TXT {filepath}: {e}")
            return ""
    
    def read_pdf(self, filepath):
        """Read PDF file content"""
        try:
            with open(filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                text = ""
                for page_num in range(min(30, len(reader.pages))):
                    text += reader.pages[page_num].extract_text()
                return text[:20000]
        except Exception as e:
            print(f"Error reading PDF {filepath}: {e}")
            return ""
    
    def read_file_content(self, filepath):
        """Read file content based on extension"""
        ext = os.path.splitext(filepath)[1].lower()
        
        if ext == '.txt':
            return self.read_txt(filepath)
        elif ext == '.pdf':
            return self.read_pdf(filepath)
        else:
            return ""
    
    def preprocess_text(self, text):
        """Clean and preprocess text"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep spaces and underscores
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text
    
    def extract_keywords(self, text, top_n=20):
        """Extract important keywords from text using simple frequency"""
        text = self.preprocess_text(text)
        
        # Enhanced stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should',
            'could', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'what', 'which', 'who',
            'when', 'where', 'why', 'how', 'all', 'each', 'every', 'both', 'few',
            'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only',
            'own', 'same', 'so', 'than', 'too', 'very', 'just', 'from', 'into',
            'as', 'by', 'about', 'between', 'through', 'during', 'before', 'after',
            'above', 'below', 'up', 'down', 'out', 'off', 'over', 'under', 'again',
            'then', 'once', 'here', 'there', 'also', 'cup', 'cups', 'tbsp', 'tsp',
            'mins', 'minutes', 'hours', 'add', 'using', 'use', 'make', 'makes',
            'one', 'two', 'three', 'four', 'five', 'well', 'said', 'like', 'get',
            'also', 'year', 'years', 'time', 'first', 'last', 'much', 'many'
        }
        
        words = text.split()
        keywords = [w for w in words if len(w) > 3 and w not in stop_words]
        
        # Count frequency
        word_freq = Counter(keywords)
        top_keywords = [word for word, count in word_freq.most_common(top_n)]
        
        return top_keywords
    
    def generate_embeddings_batch(self, filepaths):
        """
        Generate embeddings using TF-IDF for true semantic understanding
        NO PREDEFINED DOMAINS - learns from the actual content
        UPDATED: Now detects file modifications and regenerates embeddings
        """
        print("\n📊 Generating semantic embeddings...")
        
        # NEW: Check which files have been modified
        modified_files = []
        for filepath in filepaths:
            if self._has_file_changed(filepath):
                modified_files.append(filepath)
                # Invalidate old cache for modified files
                self._invalidate_cache_for_modified_file(filepath)
        
        if modified_files:
            print(f"\n⚡ Detected {len(modified_files)} modified/new files:")
            for fp in modified_files:
                print(f"   🔄 {os.path.basename(fp)}")
        
        # First pass: read all file contents
        documents = []
        valid_filepaths = []
        
        for filepath in filepaths:
            content = self.read_file_content(filepath)
            if content.strip():
                preprocessed = self.preprocess_text(content)
                documents.append(preprocessed)
                valid_filepaths.append(filepath)
                self.file_contents[filepath] = content
                # NEW: Update modification timestamp after reading
                self._update_file_timestamp(filepath)
        
        if len(documents) < 2:
            print("⚠️  Not enough documents for TF-IDF")
            return {}
        
        print(f"📄 Processing {len(documents)} documents...")
        
        # Create TF-IDF vectorizer with n-grams for better context
        # This captures semantic relationships automatically
        self.vectorizer = TfidfVectorizer(
            max_features=500,           # Top 500 most important features
            ngram_range=(1, 3),          # Unigrams, bigrams, and trigrams
            min_df=1,                    # Minimum document frequency
            max_df=0.8,                  # Maximum document frequency (ignore very common words)
            sublinear_tf=True,           # Use log scaling for term frequency
            strip_accents='unicode',
            stop_words='english'
        )
        
        # Generate TF-IDF matrix
        try:
            tfidf_matrix = self.vectorizer.fit_transform(documents)
            feature_names = self.vectorizer.get_feature_names_out()
            
            print(f"✅ Generated {tfidf_matrix.shape[1]} semantic features")
            print(f"📝 Sample features: {list(feature_names[:15])}")
            
        except Exception as e:
            print(f"❌ TF-IDF error: {e}")
            return {}
        
        # Convert to embeddings dictionary
        embeddings = {}
        
        for idx, filepath in enumerate(valid_filepaths):
            # Get dense vector for this document
            embedding = tfidf_matrix[idx].toarray()[0]
            embeddings[filepath] = embedding.tolist()
            
            # Extract top keywords for this file
            file_tfidf = tfidf_matrix[idx].toarray()[0]
            top_indices = np.argsort(file_tfidf)[-15:][::-1]  # Top 15 features
            top_keywords = [feature_names[i] for i in top_indices if file_tfidf[i] > 0]
            
            # NEW: Add indicator for modified files
            modification_marker = "🔄 UPDATED" if filepath in modified_files else ""
            
            print(f"\n📁 {os.path.basename(filepath)} {modification_marker}")
            print(f"   Top features: {top_keywords[:8]}")
            
            # Cache the result
            file_hash = self._get_file_hash(filepath)
            content = self.file_contents[filepath]
            self.cache[filepath] = {
                'hash': file_hash,
                'embedding': embeddings[filepath],
                'summary': content[:200].replace('\n', ' '),
                'keywords': top_keywords
            }
        
        self._save_cache()
        return embeddings
    
    def generate_embedding(self, filepath):
        """Generate semantic embedding for single file"""
        # NEW: Check if file has been modified
        if self._has_file_changed(filepath):
            print(f"  🔄 File modified, regenerating: {os.path.basename(filepath)}")
            self._invalidate_cache_for_modified_file(filepath)
            # Force regeneration by removing from cache
            file_hash = None
        else:
            file_hash = self._get_file_hash(filepath)
        
        # Check cache (only if file hasn't changed)
        if not self._has_file_changed(filepath) and filepath in self.cache and self.cache[filepath].get('hash') == file_hash:
            return self.cache[filepath]['embedding']
        
        # For single file, return None (need batch processing for TF-IDF)
        return None
    
    def get_file_summary(self, filepath):
        """Get cached file summary"""
        if filepath in self.cache:
            return self.cache[filepath].get('summary', '')
        
        content = self.read_file_content(filepath)
        summary = content[:200].replace('\n', ' ')
        return summary
    
    def get_file_keywords(self, filepath):
        """Get top keywords for a file"""
        # NEW: If file was modified, return empty (will be regenerated in next batch)
        if self._has_file_changed(filepath):
            return []
        
        if filepath in self.cache:
            return self.cache[filepath].get('keywords', [])
        return []
    
    def clear_cache_entry(self, filepath):
        """Remove file from cache"""
        if filepath in self.cache:
            del self.cache[filepath]
            self._save_cache()
        
        # NEW: Also remove from modification cache
        if filepath in self.file_modification_times:
            del self.file_modification_times[filepath]
            self._save_modification_cache()
    
    def get_common_themes(self, filepaths):
        """
        Discover common themes across files without predefined categories
        """
        if not self.vectorizer or not filepaths:
            return []
        
        all_keywords = []
        for filepath in filepaths:
            keywords = self.get_file_keywords(filepath)
            all_keywords.extend(keywords[:10])
        
        if not all_keywords:
            return []
        
        # Find most common themes
        keyword_counts = Counter(all_keywords)
        common_themes = [word for word, count in keyword_counts.most_common(3) if count > 1]
        
        return common_themes
    
    def invalidate_file_cache(self, filepath):
        """NEW: Force invalidation of a specific file's cache"""
        if filepath in self.file_modification_times:
            del self.file_modification_times[filepath]
        if filepath in self.file_contents:
            del self.file_contents[filepath]
        if filepath in self.cache:
            del self.cache[filepath]
        self._save_cache()
        self._save_modification_cache()
        print(f"  🗑️  Invalidated cache for: {os.path.basename(filepath)}")
    
    def clear_all_caches(self):
        """NEW: Clear all cached data"""
        self.file_contents = {}
        self.cache = {}
        self.file_modification_times = {}
        self._save_cache()
        self._save_modification_cache()
        print("  🗑️  Cleared all caches")