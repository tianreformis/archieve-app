"""
SQLAlchemy Models
Model untuk arsip dokumen
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Float
from sqlalchemy.sql import func
from database import Base

class Archive(Base):
    """Model untuk dokumen arsip"""
    
    __tablename__ = "archives"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)  # Nama file asli
    stored_filename = Column(String, nullable=False)  # Nama file di storage (unique)
    filepath = Column(String, nullable=False)  # Path lengkap
    file_size = Column(Integer, nullable=False)  # Ukuran dalam bytes
    mime_type = Column(String, nullable=False)  # Tipe MIME
    title = Column(String, nullable=True)  # Judul dokumen
    description = Column(Text, nullable=True)  # Deskripsi
    tags = Column(String, nullable=True)  # Tags (comma-separated)
    category = Column(String, nullable=True)  # Kategori
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Archive(id={self.id}, filename='{self.filename}')>"
