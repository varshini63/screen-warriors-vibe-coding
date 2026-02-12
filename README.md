# PS-3 SEFS - Semantic Entropy File System

An AI-powered intelligent file manager that automatically organizes files based on their semantic content using Machine Learning.

---

## 📖 Description

SEFS (Semantic Entropy File System) is a revolutionary file management system that goes beyond traditional filename-based organization. It reads and understands the actual content of your files, then automatically clusters and organizes them into semantically meaningful folders.

### Key Features

- 🤖 **Automatic Content Understanding**: Reads PDFs and text files to understand their content
- 🧠 **Semantic Clustering**: Uses TF-IDF and Machine Learning to group similar files
- 📁 **Intelligent Organization**: Creates meaningful folder names and organizes files automatically
- 📊 **Interactive Visualization**: Beautiful graph-based UI showing file relationships
- ⚡ **Real-Time Updates**: Instant feedback when files are added, modified, or deleted
- 🔄 **Folder Sync**: Respects manual folder renames and syncs automatically
- 💬 **AI Summaries**: Google Gemini-powered summaries for quick content overview
- 📅 **File Metadata**: Track creation time, modification time, and file details

### Problem Solved

Traditional file systems organize by filename and date, requiring hours of manual work to semantically organize documents. SEFS automates this entire process, saving time and discovering hidden relationships between files.

---

## 🛠️ Tech Stack

### Backend
- **Python 3.8+** - Core language
- **Flask 3.1.0** - Web framework
- **Flask-SocketIO 5.4.1** - Real-time WebSocket communication
- **scikit-learn 1.5.2** - Machine Learning (TF-IDF, Clustering)
- **NumPy 1.26.4** - Numerical computations
- **Watchdog 6.0.0** - File system monitoring
- **PyPDF2 3.0.1** - PDF text extraction
- **Google Generative AI** - AI-powered summaries (Gemini API)

### Frontend
- **React 18** - UI framework
- **Socket.IO Client** - Real-time communication
- **HTML5 Canvas** - Graph visualization
- **CSS3** - Modern styling with glassmorphism effects

### Architecture
- **Real-time monitoring** with OS-level file system events
- **WebSocket communication** for instant updates
- **Machine Learning pipeline** with TF-IDF vectorization
- **Hierarchical clustering** with cosine similarity
- **Caching system** for performance optimization

---

## 🚀 How to Run the Project

### Prerequisites

- **Python 3.8 or higher**
- **Node.js 14 or higher**
- **npm or yarn**
- **Git** (for cloning)

### Step 1: Clone the Repository
```bash
git clone <your-repository-url>
cd sefs-project
```

### Step 2: Configure Root Folder

Edit `backend/config.py` and set your monitoring folder:
```python
ROOT_FOLDER = "D:/path/to/your/folder"  # Use forward slashes
```

**Important**: Use forward slashes (`/`) even on Windows!

### Step 3: Setup Backend
```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Start the Flask server
python app.py
```

Backend will start on `http://localhost:5000`

### Step 4: Setup Frontend (New Terminal)
```bash
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install

# Start React development server
npm start
```

Frontend will start on `http://localhost:3000` and automatically open in your browser.

### Step 5: Add Files

1. Add `.txt` or `.pdf` files to your configured `ROOT_FOLDER`
2. Watch them automatically cluster in real-time!
3. Click on any file to see AI-generated summaries

---

## 📦 Dependencies

### Backend (`backend/requirements.txt`)
```txt
Flask==3.1.0
Flask-CORS==5.0.0
Flask-SocketIO==5.4.1
python-socketio==5.11.4
watchdog==6.0.0
scikit-learn==1.5.2
numpy==1.26.4
PyPDF2==3.0.1
google-generativeai==0.3.2
```

### Frontend (`frontend/package.json`)
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "socket.io-client": "^4.5.4"
  }
}
```

### Installation Commands
```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend  
cd frontend
npm install
```

---

## ⚙️ Configuration

### Backend Configuration (`backend/config.py`)
```python
# Root folder to monitor (REQUIRED - Change this!)
ROOT_FOLDER = "D:/your/path/here"

# Supported file types
SUPPORTED_EXTENSIONS = ['.txt', '.pdf']  #you can add docx also

# Clustering parameters
MIN_CLUSTER_SIZE = 2
SIMILARITY_THRESHOLD = 0.12

# Server configuration
FLASK_PORT = 5000
```

### Google Gemini API Key

The AI summary feature uses Google's Gemini API. The API key is included in `backend/ai_summary_service.py`:
```python
api_key = "YOUR_API_KEY_HERE"
```

---

## 📁 Project Structure
```
sefs-project/
├── backend/
│   ├── app.py                    # Main Flask server
│   ├── config.py                 # Configuration settings
│   ├── semantic_processor.py    # TF-IDF & embeddings
│   ├── clustering_engine.py     # ML clustering logic
│   ├── file_monitor.py          # File system monitoring
│   ├── folder_sync.py           # Folder rename detection
│   ├── ai_summary_service.py    # Gemini AI integration
│   ├── requirements.txt         # Python dependencies
│   └── file_cache.json          # Auto-generated cache
│
├── frontend/
│   ├── src/
│   │   ├── App.js               # Main React component
│   │   ├── App.css              # Global styles
│   │   └── components/
│   │       ├── FileGraph.js     # Graph visualization
│   │       ├── FileGraph.css    # Graph styles
│   │       ├── FileNode.js      # Individual file nodes
│   │       └── FileNode.css     # Node styles
│   ├── package.json             # Node dependencies
│   └── public/
│       └── index.html
│
└── README.md
```

---

## 🎯 Usage Guide

### Basic Workflow

1. **Start the servers** (backend + frontend)
2. **Add files** to your configured folder
3. **Watch automatic clustering** happen in 2-3 seconds
4. **Explore the graph** visualization
5. **Click files** to see AI summaries and metadata
6. **Rename folders** manually - system syncs automatically

---

## ⚠️ Important Instructions

### 1. **ROOT_FOLDER Configuration**
- **Must use forward slashes** (`/`) even on Windows
- **Must be an absolute path**
- Example: `D:/Documents/test_folder` ✅
- Wrong: `D:\Documents\test_folder` ❌

### 2. **Port Conflicts**
If ports 5000 or 3000 are already in use:

**Backend (port 5000):**
```python
# In backend/app.py, change:
FLASK_PORT = 5001  # Or any available port
```

**Frontend (port 3000):**
```bash
# Set PORT environment variable
PORT=3001 npm start
```

## Demo Video Link of MVP:
https://drive.google.com/file/d/1xpRo_sWLjXT9YZ9EPF4ZMCy9O4qXFlIQ/view?usp=sharing

## Demo Images of MVP:

<img width="1905" height="871" alt="image" src="https://github.com/user-attachments/assets/01a3e2a5-5d9c-4321-9810-b4371272ecd0" />

<img width="1908" height="863" alt="image" src="https://github.com/user-attachments/assets/9f96176e-a9db-4c2b-b0c1-9c74b36c8dd8" />

<img width="1907" height="835" alt="image" src="https://github.com/user-attachments/assets/5fc9b7c2-7616-45ce-bcf5-f1a49dae1f12" />

<img width="558" height="875" alt="image" src="https://github.com/user-attachments/assets/33fa17ea-eb16-491c-8af0-5e53f5f41532" />

<img width="547" height="745" alt="image" src="https://github.com/user-attachments/assets/aa2df464-30b5-424c-8ae7-f4496154122e" />

<img width="557" height="577" alt="image" src="https://github.com/user-attachments/assets/b081d65f-1a38-4d37-9293-888c2766211a" />










---

**Built with ❤️ using Python, React, and Machine Learning**
