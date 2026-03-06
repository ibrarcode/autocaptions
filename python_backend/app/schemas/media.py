from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class MediaFileResponse(BaseModel):
    """Media file response schema"""
    id: str
    filename: str
    original_name: str
    mime_type: str
    file_size: int
    duration: Optional[float]
    width: Optional[int]
    height: Optional[int]
    format: str
    status: str
    user_id: str
    project_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MediaFileListResponse(BaseModel):
    """Media file list response with pagination"""
    items: list[MediaFileResponse]
    total: int
    skip: int
    limit: int
