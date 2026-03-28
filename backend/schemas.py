"""
Pydantic Schemas
Schema untuk request/response validation
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ArchiveBase(BaseModel):
    """Base schema untuk Archive"""
    title: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[str] = None
    category: Optional[str] = None

class ArchiveCreate(ArchiveBase):
    """Schema untuk create archive (metadata only)"""
    pass

class ArchiveResponse(ArchiveBase):
    """Schema untuk response"""
    id: int
    filename: str
    file_size: int
    mime_type: str
    filepath: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ArchiveSearchResponse(BaseModel):
    """Schema untuk search response"""
    total: int
    archives: list[ArchiveResponse]
