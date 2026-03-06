from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.db.models import Caption, Transcription, User
from app.schemas.caption import (
    CaptionResponse,
    CaptionApplyRequest,
    CaptionExportResponse,
    TemplateResponse,
)
from app.routes.auth import get_current_user
from app.services.caption import CaptionService
from app.services.storage import StorageService
from app.utils.exceptions import NotFoundError, ValidationError
from app.core.logging import get_logger

router = APIRouter(prefix="/api/v1/captions", tags=["captions"])
logger = get_logger(__name__)
caption_service = CaptionService()
storage_service = StorageService()


@router.get("/templates", response_model=dict)
async def list_templates() -> dict:
    """List available caption templates"""
    return caption_service.get_default_templates()


@router.post("/{transcription_id}/apply", response_model=CaptionResponse, status_code=status.HTTP_201_CREATED)
async def apply_caption_template(
    transcription_id: str,
    request: CaptionApplyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CaptionResponse:
    """Apply caption template to transcription"""
    # Verify transcription ownership
    transcription = (
        db.query(Transcription)
        .filter(
            Transcription.id == request.transcription_id or Transcription.id == transcription_id,
            Transcription.user_id == current_user.id,
        )
        .first()
    )
    
    if not transcription:
        raise NotFoundError("Transcription")
    
    if not transcription.raw_text:
        raise ValidationError("Transcription has no text content")
    
    # Apply template
    formatted_content = caption_service.apply_template(
        transcription.raw_text,
        request.template_id,
        transcription.segments,
    )
    
    # Create caption record
    caption = Caption(
        transcription_id=transcription.id,
        template_id=request.template_id,
        content=formatted_content,
        format="text",
        status="GENERATED",
    )
    db.add(caption)
    db.commit()
    db.refresh(caption)
    
    logger.info(f"Caption generated: {caption.id} for transcription {transcription_id}")
    return CaptionResponse.from_orm(caption)


@router.get("/{transcription_id}/export", response_model=CaptionExportResponse)
async def export_caption(
    transcription_id: str,
    format: str = "srt",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CaptionExportResponse:
    """Export transcription as subtitles"""
    if format not in ["srt", "vtt", "json"]:
        raise ValidationError(f"Unsupported format: {format}")
    
    # Verify transcription ownership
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
    
    if not transcription.segments:
        raise ValidationError("Transcription has no segments")
    
    # Generate subtitles
    subtitle_content = caption_service.generate_subtitles(
        transcription.segments,
        format=format,
    )
    
    # Save to file
    filename = f"subtitles_{transcription_id}.{format}"
    export_path = storage_service.save_caption_output(
        subtitle_content,
        current_user.id,
        transcription.media_file.project_id,
        filename,
    )
    
    logger.info(f"Captions exported: {export_path} as {format}")
    return CaptionExportResponse(
        export_path=export_path,
        format=format,
        content=subtitle_content if format == "json" else None,
    )


@router.get("/{caption_id}", response_model=CaptionResponse)
async def get_caption(
    caption_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CaptionResponse:
    """Get caption details"""
    caption = (
        db.query(Caption)
        .filter(Caption.id == caption_id)
        .first()
    )
    
    if not caption:
        raise NotFoundError("Caption")
    
    # Verify ownership through transcription
    if caption.transcription.user_id != current_user.id:
        raise NotFoundError("Caption")
    
    return CaptionResponse.from_orm(caption)


@router.delete("/{caption_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_caption(
    caption_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete caption"""
    caption = (
        db.query(Caption)
        .filter(Caption.id == caption_id)
        .first()
    )
    
    if not caption:
        raise NotFoundError("Caption")
    
    # Verify ownership
    if caption.transcription.user_id != current_user.id:
        raise NotFoundError("Caption")
    
    # Delete export file if exists
    if caption.export_path:
        try:
            storage_service.delete_file(caption.export_path)
        except Exception as e:
            logger.warning(f"Error deleting caption file: {e}")
    
    db.delete(caption)
    db.commit()
    
    logger.info(f"Caption deleted: {caption_id}")
