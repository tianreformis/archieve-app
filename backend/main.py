"""
Archives App - FastAPI Backend
Aplikasi pengarsipan dokumen dengan upload, download, dan search
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Query, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import or_
import shutil
import uuid
import os
from pathlib import Path
from datetime import datetime
from typing import Optional

from database import engine, get_db, Base
from models import Archive
from schemas import ArchiveResponse, ArchiveSearchResponse

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Archives API",
    description="Aplikasi pengarsipan dokumen dengan upload, download, dan search",
    version="1.0.0"
)

# CORS - allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Production: specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup uploads directory
BASE_DIR = Path(__file__).parent
UPLOADS_DIR = BASE_DIR / "uploads"
UPLOADS_DIR.mkdir(exist_ok=True)

# ============ HELPER FUNCTIONS ============

def get_file_size(file_path: Path) -> int:
    """Get file size in bytes"""
    return file_path.stat().st_size

def get_mime_type(filename: str) -> str:
    """Simple mime type detection"""
    ext = filename.split(".")[-1].lower()
    mime_types = {
        "pdf": "application/pdf",
        "doc": "application/msword",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "xls": "application/vnd.ms-excel",
        "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
        "gif": "image/gif",
        "txt": "text/plain",
        "csv": "text/csv",
        "zip": "application/zip",
        "rar": "application/vnd.rar",
        "mp4": "video/mp4",
        "mp3": "audio/mpeg",
    }
    return mime_types.get(ext, "application/octet-stream")

# ============ API ENDPOINTS ============

@app.get("/")
async def root():
    """Root endpoint - API info"""
    return {
        "message": "Archives API",
        "version": "1.0.0",
        "endpoints": {
            "archives": "GET /archives",
            "upload": "POST /upload",
            "download": "GET /download/{id}",
            "delete": "DELETE /archive/{id}"
        }
    }

@app.get("/archives", response_model=ArchiveSearchResponse)
async def get_archives(
    search: Optional[str] = Query(None, description="Search query (filename, title, description, tags)"),
    category: Optional[str] = Query(None, description="Filter by category"),
    skip: int = Query(0, ge=0, description="Offset"),
    limit: int = Query(50, ge=1, le=100, description="Limit"),
    db: Session = Depends(get_db)
):
    """
    GET /archives - List semua arsip dengan search & filter
    
    Query parameters:
    - search: Cari berdasarkan filename, title, description, atau tags
    - category: Filter berdasarkan kategori
    - skip: Offset untuk pagination
    - limit: Jumlah hasil (max 100)
    """
    # Build query
    query = db.query(Archive)
    
    # Apply search filter
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            or_(
                Archive.filename.ilike(search_pattern),
                Archive.title.ilike(search_pattern),
                Archive.description.ilike(search_pattern),
                Archive.tags.ilike(search_pattern),
            )
        )
    
    # Apply category filter
    if category:
        query = query.filter(Archive.category == category)
    
    # Get total count
    total = query.count()
    
    # Execute query with pagination
    archives = query.offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "archives": archives
    }

@app.post("/upload", response_model=ArchiveResponse)
async def upload_archive(
    file: UploadFile = File(..., description="File to upload"),
    title: Optional[str] = Form(None, description="Document title"),
    description: Optional[str] = Form(None, description="Document description"),
    tags: Optional[str] = Form(None, description="Comma-separated tags"),
    category: Optional[str] = Form(None, description="Category"),
    db: Session = Depends(get_db)
):
    """
    POST /upload - Upload file arsip baru
    
    Form data:
    - file: File yang akan diupload
    - title: Judul dokumen (optional)
    - description: Deskripsi dokumen (optional)
    - tags: Tags comma-separated (optional)
    - category: Kategori (optional)
    """
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    # Generate unique filename untuk storage
    file_ext = Path(file.filename).suffix
    stored_filename = f"{uuid.uuid4().hex}{file_ext}"
    file_path = UPLOADS_DIR / stored_filename
    
    # Save file
    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
    
    # Create database record
    archive = Archive(
        filename=file.filename,
        stored_filename=stored_filename,
        filepath=str(file_path),
        file_size=get_file_size(file_path),
        mime_type=get_mime_type(file.filename),
        title=title,
        description=description,
        tags=tags,
        category=category
    )
    
    db.add(archive)
    db.commit()
    db.refresh(archive)
    
    return archive

@app.get("/download/{archive_id}", response_class=FileResponse)
async def download_archive(
    archive_id: int,
    db: Session = Depends(get_db)
):
    """
    GET /download/{id} - Download file arsip
    
    Returns file dengan appropriate Content-Type dan Content-Disposition
    """
    # Get archive from database
    archive = db.query(Archive).filter(Archive.id == archive_id).first()
    
    if not archive:
        raise HTTPException(status_code=404, detail="Archive not found")
    
    # Check if file exists
    if not os.path.exists(archive.filepath):
        raise HTTPException(status_code=404, detail="File not found on server")
    
    # Return file with proper headers
    return FileResponse(
        path=archive.filepath,
        filename=archive.filename,
        media_type=archive.mime_type,
        headers={
            "Content-Disposition": f'attachment; filename="{archive.filename}"'
        }
    )

@app.get("/archive/{archive_id}", response_model=ArchiveResponse)
async def get_archive_detail(
    archive_id: int,
    db: Session = Depends(get_db)
):
    """
    GET /archive/{id} - Get detail arsip by ID
    """
    archive = db.query(Archive).filter(Archive.id == archive_id).first()
    
    if not archive:
        raise HTTPException(status_code=404, detail="Archive not found")
    
    return archive

@app.delete("/archive/{archive_id}")
async def delete_archive(
    archive_id: int,
    db: Session = Depends(get_db)
):
    """
    DELETE /archive/{id} - Delete arsip dan file-nya
    """
    # Get archive
    archive = db.query(Archive).filter(Archive.id == archive_id).first()
    
    if not archive:
        raise HTTPException(status_code=404, detail="Archive not found")
    
    # Delete file from storage
    try:
        if os.path.exists(archive.filepath):
            os.remove(archive.filepath)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete file: {str(e)}")
    
    # Delete from database
    db.delete(archive)
    db.commit()
    
    return {"message": "Archive deleted successfully", "id": archive_id}

@app.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    """
    GET /stats - Get statistik arsip
    """
    total_archives = db.query(Archive).count()
    total_size = db.query(Archive.file_size).with_entities(func.sum(Archive.file_size)).scalar() or 0
    
    # Get categories count
    categories = db.query(Archive.category, func.count(Archive.id)).group_by(Archive.category).all()
    
    return {
        "total_archives": total_archives,
        "total_size_bytes": total_size,
        "total_size_mb": round(total_size / (1024 * 1024), 2),
        "categories": {cat: count for cat, count in categories if cat}
    }

# Import func for stats
from sqlalchemy import func

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
