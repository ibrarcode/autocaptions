from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TemplateResponse(BaseModel):
    """Template response schema"""
    id: str
    name: str
    description: Optional[str] = None
    pattern: str
    is_active: bool
    is_default: bool
    icon: Optional[str] = None
    tags: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TemplateListResponse(BaseModel):
    """Template list response"""
    items: list[TemplateResponse]
    total: int


class CaptionResponse(BaseModel):
    """Caption response schema"""
    id: str
    transcription_id: str
    template_id: str
    content: str
    format: str
    status: str
    export_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CaptionApplyRequest(BaseModel):
    """Apply template to transcription request"""
    transcription_id: str = Field(..., description="Transcription ID")
    template_id: str = Field(..., description="Template ID")


class CaptionExportResponse(BaseModel):
    """Caption export response"""
    export_path: str
    format: str
    content: Optional[str] = None
