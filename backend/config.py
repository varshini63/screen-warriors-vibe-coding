import os
from pathlib import Path

# Root folder to monitor
ROOT_FOLDER = "D:/varshini songs/imp pdfs/vibe_coding"

# Ensure root folder exists
Path(ROOT_FOLDER).mkdir(parents=True, exist_ok=True)

# Supported file types
SUPPORTED_EXTENSIONS = ['.txt', '.pdf']

# Clustering parameters
MIN_CLUSTER_SIZE = 2
SIMILARITY_THRESHOLD = 0.12  # Even more aggressive for better grouping

# Server configuration
FLASK_PORT = 5000
SOCKET_IO_ASYNC_MODE = 'threading'

# File metadata cache
CACHE_FILE = os.path.join(os.path.dirname(__file__), 'file_cache.json')