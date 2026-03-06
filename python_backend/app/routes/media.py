from fastapi import APIRouter, Depends, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from app.db.base import get_db
from app.db.models import MediaFile, Project, User
from app.schemas.media import MediaFileResponse, MediaFileListResponse
from app.routes.auth import get_current_user
from app.services.storage import StorageService
from app.utils.exceptions import NotFoundError, FileError
from app.core.logging import get_logger

router = APIRouter(prefix="/api/v1/media", tags=["media"])
logger = get_logger(__name__)
storage_service = StorageService()


@router.post("/upload", response_model=MediaFileResponse, status_code=status.HTTP_201_CREATED)
async def upload_media(
    project_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MediaFileResponse:
    """Upload media file to project"""
    # Verify project ownership
    project = (
        db.query(Project)
        .filter(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
        .first()
    )
    
    if not project:
        raise NotFoundError("Project")
    
    # Validate file
    file_size = await file.read()
    await file.seek(0)  # Reset for actual read
    
    storage_service.validate_file(file.filename, len(file_size))
    
    # Save file
    file_path = await storage_service.save_upload(file, current_user.id, project_id)
    
    # Create media record
    media = MediaFile(
        filename=file.filename,
        original_name=file.filename,
        mime_type=file.content_type,
        file_size=len(file_size),
        upload_path=file_path,
        status="PENDING",
        user_id=current_user.id,
        project_id=project_id,
    )
    db.add(media)
    db.commit()
    db.refresh(media)
    
    logger.info(f"Media uploaded: {media.id} by user {current_user.id}")
    return MediaFileResponse.from_orm(media)


@router.get("", response_model=MediaFileListResponse)
async def list_media(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 50,
) -> MediaFileListResponse:
    """List media files in project"""
    # Verify project ownership
    project = (
        db.query(Project)
        .filter(
            Project.id == project_id,
            Project.user_id == current_user.id,
        )
        .first()
    )
    
    if not project:
        raise NotFoundError("Project")
    
    # Get media files
    query = db.query(MediaFile).filter(
        MediaFile.project_id == project_id,
        MediaFile.user_id == current_user.id,
    )
    
    total = query.count()
    media_files = query.offset(skip).limit(limit).all()
    
    return MediaFileListResponse(
        items=[MediaFileResponse.from_orm(m) for m in media_files],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/{media_id}", response_model=MediaFileResponse)
async def get_media(
    media_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MediaFileResponse:
    """Get media file details"""
    media = (
        db.query(MediaFile)
        .filter(
            MediaFile.id == media_id,
            MediaFile.user_id == current_user.id,
        )
        .first()
    )
    
    if not media:
        raise NotFoundError("Media file")
    
    return MediaFileResponse.from_orm(media)


@router.delete("/{media_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_media(
    media_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete media file"""
    media = (
        db.query(MediaFile)
        .filter(
            MediaFile.id == media_id,
            MediaFile.user_id == current_user.id,
        )
        .first()
    )
    
    if not media:
        raise NotFoundError("Media file")
    
    # Delete file from storage
    if media.upload_path:
        storage_service.delete_file(media.upload_path)
    
    db.delete(media)
    db.commit()
    
    logger.info(f"Media deleted: {media_id}")
