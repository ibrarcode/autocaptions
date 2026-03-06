from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from app.db.base import get_db
from app.db.models import Transcription, MediaFile, User
from app.schemas.transcription import (
    TranscriptionResponse,
    TranscriptionStatusResponse,
)
from app.routes.auth import get_current_user
from app.utils.exceptions import NotFoundError
from app.core.logging import get_logger

router = APIRouter(prefix="/api/v1/transcriptions", tags=["transcriptions"])
logger = get_logger(__name__)


@router.get("/{media_id}", response_model=TranscriptionResponse)
async def get_transcription(
    media_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TranscriptionResponse:
    """Get transcription for media file"""
    # Verify media ownership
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
    
    # Get transcription
    transcription = (
        db.query(Transcription)
        .filter(
            Transcription.media_file_id == media_id,
            Transcription.user_id == current_user.id,
        )
        .first()
    )
    
    if not transcription:
        raise NotFoundError("Transcription")
    
    return TranscriptionResponse.from_orm(transcription)


@router.get("/{media_id}/status", response_model=TranscriptionStatusResponse)
async def get_transcription_status(
    media_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TranscriptionStatusResponse:
    """Get transcription status"""
    # Verify media ownership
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
    
    # Get transcription
    transcription = (
        db.query(Transcription)
        .filter(
            Transcription.media_file_id == media_id,
            Transcription.user_id == current_user.id,
        )
        .first()
    )
    
    if not transcription:
        raise NotFoundError("Transcription")
    
    return TranscriptionStatusResponse.from_orm(transcription)


@router.post("/{media_id}/start", response_model=TranscriptionStatusResponse, status_code=status.HTTP_202_ACCEPTED)
async def start_transcription(
    media_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TranscriptionStatusResponse:
    """Start transcription job for media file"""
    from app.workers.tasks import transcribe_media_task
    
    # Verify media ownership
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
    
    # Check if transcription already exists
    existing = (
        db.query(Transcription)
        .filter(
            Transcription.media_file_id == media_id,
            Transcription.user_id == current_user.id,
        )
        .first()
    )
    
    if existing:
        if existing.status == "PENDING" or existing.status == "PROCESSING":
            return TranscriptionStatusResponse.from_orm(existing)
    
    # Create transcription record
    transcription = Transcription(
        media_file_id=media_id,
        user_id=current_user.id,
        status="PENDING",
        provider="whisper",
    )
    db.add(transcription)
    db.commit()
    db.refresh(transcription)
    
    # Queue transcription task
    transcribe_media_task.delay(transcription.id, media_id)
    
    logger.info(f"Transcription started: {transcription.id} for media {media_id}")
    return TranscriptionStatusResponse.from_orm(transcription)


@router.delete("/{transcription_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transcription(
    transcription_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete transcription"""
    transcription = (
        db.query(Transcription)
        .filter(
            Transcription.id == transcription_id,
            Transcription.user_id == current_user.id,
        )
        .first()
    )
    
    if not transcription:
        raise NotFoundError("Transcription")
    
    db.delete(transcription)
    db.commit()
    
    logger.info(f"Transcription deleted: {transcription_id}")
