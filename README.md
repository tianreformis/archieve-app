# 📁 Archives App - Aplikasi Pengarsipan Dokumen

Aplikasi pengarsipan dokumen dengan upload, download, search, dan manajemen file.

## 🏗️ Arsitektur

```
archives-app/
├── backend/
│   ├── main.py           # FastAPI app + API endpoints
│   ├── database.py       # SQLite + SQLAlchemy config
│   ├── models.py         # SQLAlchemy models
│   ├── schemas.py        # Pydantic schemas
│   ├── uploads/          # File storage (auto-created)
│   └── requirements.txt  # Python dependencies
└── frontend/
    └── index.html        # Alpine.js + Tailwind CSS + Axios
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Run Backend

```bash
python main.py
```

Server akan jalan di: **http://localhost:8001**

### 3. Open Frontend

Buka `frontend/index.html` di browser, atau serve pake simple HTTP server:

```bash
cd frontend
python -m http.server 3000
```

Buka: **http://localhost:3000**

## 📡 API Endpoints

### GET `/`
Info API dan available endpoints.

### GET `/archives`
List semua arsip dengan search & filter.

**Query Parameters:**
- `search` (optional): Cari berdasarkan filename, title, description, tags
- `category` (optional): Filter by kategori
- `skip` (optional): Offset pagination (default: 0)
- `limit` (optional): Limit hasil (default: 50, max: 100)

**Response:**
```json
{
  "total": 10,
  "archives": [
    {
      "id": 1,
      "filename": "document.pdf",
      "title": "Laporan Keuangan",
      "file_size": 1024000,
      "mime_type": "application/pdf",
      "category": "Keuangan",
      "tags": "laporan, 2024, q1",
      "created_at": "2024-01-15T10:30:00"
    }
  ]
}
```

### POST `/upload`
Upload file arsip baru.

**Content-Type:** `multipart/form-data`

**Form Fields:**
- `file` (required): File yang akan diupload
- `title` (optional): Judul dokumen
- `description` (optional): Deskripsi dokumen
- `tags` (optional): Tags comma-separated
- `category` (optional): Kategori dokumen

**Response:** Archive object

### GET `/download/{id}`
Download file arsip by ID.

Returns file dengan `Content-Disposition: attachment`.

### GET `/archive/{id}`
Get detail arsip by ID.

### DELETE `/archive/{id}`
Delete arsip dan file-nya dari storage.

**Response:**
```json
{
  "message": "Archive deleted successfully",
  "id": 1
}
```

### GET `/stats`
Get statistik arsip.

**Response:**
```json
{
  "total_archives": 10,
  "total_size_bytes": 10485760,
  "total_size_mb": 10.0,
  "categories": {
    "Keuangan": 5,
    "Legal": 3,
    "HR": 2
  }
}
```

## 🎨 Frontend Features

- **Upload Form** - Drag & drop file dengan metadata
- **Search** - Real-time search (debounced 500ms)
- **Filter by Category** - Dropdown filter kategori
- **Card UI** - Preview metadata dalam card
- **File Icons** - Icon berdasarkan MIME type
- **Download** - Direct download link
- **Delete** - Delete archive dengan confirmation
- **Stats Dashboard** - Total archives, size, categories
- **Toast Notifications** - Success/error feedback

## 🛠️ Tech Stack

**Backend:**
- FastAPI - Web framework
- SQLAlchemy - ORM
- SQLite - Database
- Python-multipart - File upload handling

**Frontend:**
- Alpine.js - Reactive framework (lightweight)
- Tailwind CSS - Styling
- Axios - HTTP client

## 📁 File Storage

File disimpan di folder `backend/uploads/` dengan nama unik (UUID) untuk menghindari konflik.

Metadata file disimpan di database SQLite (`archives.db`).

## 🔧 Configuration

### Change Upload Directory

Edit `main.py`:
```python
UPLOADS_DIR = BASE_DIR / "uploads"  # Change path here
```

### Change Database

Edit `database.py`:
```python
DATABASE_URL = "sqlite:///archives.db"  # Change path here
```

### Enable CORS for Specific Origin

Edit `main.py`:
```python
allow_origins=["http://localhost:3000"],  # Specify frontend URL
```

## 🧪 Testing with cURL

### Upload File
```bash
curl -X POST "http://localhost:8001/upload" \
  -F "file=@document.pdf" \
  -F "title=Laporan Keuangan" \
  -F "category=Keuangan" \
  -F "tags=laporan, 2024, q1"
```

### Search Archives
```bash
curl "http://localhost:8001/archives?search=keuangan"
```

### Download File
```bash
curl -O "http://localhost:8001/download/1"
```

### Get Stats
```bash
curl "http://localhost:8001/stats"
```

## 📝 Notes

- File size tidak dibatasi (adjust sesuai kebutuhan)
- Supported file types: semua type (validasi bisa ditambahkan)
- Search case-insensitive
- Pagination default 50 items per page

---

**Created by:** Tianreformis  
**Date:** 2026-03-28  
**License:** MIT
