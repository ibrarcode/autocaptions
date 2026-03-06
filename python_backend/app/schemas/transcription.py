from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class SegmentSchema(BaseModel):
    """Transcription segment schema"""
    id: Optional[str] = None
    start_time: float
    end_time: float
    text: str
    confidence: Optional[float] = None
    speaker: Optional[str] = None
    order: int

    class Config:
        from_attributes = True


class TranscriptionResponse(BaseModel):
    """Transcription response schema"""
    id: str
    media_file_id: str
    user_id: str
    provider: str
    status: str
    raw_text: Optional[str] = None
    confidence: Optional[float] = None
    processing_time: Optional[int] = None
    segments: List[SegmentSchema] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TranscriptionListResponse(BaseModel):
    """Transcription list response"""
    items: list[TranscriptionResponse]
    total: int
    skip: int
    limit: int


class TranscriptionStatusResponse(BaseModel):
    """Transcription status response"""
    id: str
    status: str
    error_message: Optional[str] = None
