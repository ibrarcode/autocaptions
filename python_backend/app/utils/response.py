from typing import List, Optional
from pydantic import BaseModel


class SuccessResponse(BaseModel):
    """Standard success response"""
    success: bool = True
    status_code: int
    message: str
    data: Optional[dict] = None


class ErrorResponse(BaseModel):
    """Standard error response"""
    success: bool = False
    status_code: int
    message: str
    code: str
    details: Optional[dict] = None


class PaginatedResponse(BaseModel):
    """Paginated response"""
    items: List
    total: int
    skip: int
    limit: int
