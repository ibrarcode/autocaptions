import time
from sqlalchemy.orm import Session
from app.db.base import SessionLocal
from app.db.models import Transcription, Segment, MediaFile, Caption
from app.services.transcription import TranscriptionService
from app.services.storage import StorageService
from app.core.logging import get_logger
from app.workers.celery_app import celery_app

logger = get_logger(__name__)
storage_service = StorageService()
transcription_service = TranscriptionService()


@celery_app.task(bind=True, name="transcribe_media")
def transcribe_media_task(self, transcription_id: str, media_id: str):
    """
    Celery task to transcribe media file
    
    Args:
        transcription_id: Transcription record ID
        media_id: Media file ID
    """
    db = SessionLocal()
    
    try:
        logger.info(f"Starting transcription task: {transcription_id}")
        
        # Get transcription and media records
        transcription = db.query(Transcription).filter(
            Transcription.id == transcription_id
        ).first()
        
        if not transcription:
            logger.error(f"Transcription not found: {transcription_id}")
            return
        
        media = db.query(MediaFile).filter(
            MediaFile.id == media_id
        ).first()
        
        if not media:
            logger.error(f"Media file not found: {media_id}")
            transcription.status = "FAILED"
            transcription.error_message = "Media file not found"
            db.commit()
            return
        
        # Update status to PROCESSING
        transcription.status = "PROCESSING"
        db.commit()
        
        # Extract audio from video
        logger.info(f"Extracting audio from {media.upload_path}")
        audio_path, duration, dimensions = storage_service.extract_audio_from_video(
            media.upload_path,
            transcription.user_id,
        )
        
        # Update media with metadata
        media.duration = duration
        media.width = dimensions[0]
        media.height = dimensions[1]
        media.status = "PROCESSING"
        db.commit()
        
        # Full audio path
        full_audio_path = str(storage_service.temp_dir / audio_path)
        
        # Perform transcription
        logger.info(f"Transcribing audio: {full_audio_path}")
        start_time = time.time()
        result = transcription_service.transcribe(full_audio_path)
        processing_time = int((time.time() - start_time) * 1000)
        
        # Update transcription with results
        transcription.raw_text = result.text
        transcription.confidence = result.confidence
        transcription.processing_time = processing_time
        transcription.status = "COMPLETED"
        
        # Create segments
        for segment in result.segments:
            seg = Segment(
                transcription_id=transcription.id,
                start_time=segment.start_time,
                end_time=segment.end_time,
                text=segment.text,
                confidence=segment.confidence,
                speaker=segment.speaker,
            )
            db.add(seg)
        
        # Update media status
        media.status = "COMPLETED"
        
        db.commit()
        
        logger.info(
            f"Transcription completed: {transcription_id}, "
            f"Duration: {processing_time}ms, Confidence: {result.confidence}"
        )
        
        # Cleanup temp files
        storage_service.cleanup_temp_files(transcription.user_id)
        
        return {
            "transcription_id": transcription_id,
            "status": "completed",
            "processing_time": processing_time,
            "segments": len(result.segments),
        }
        
    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        transcription = db.query(Transcription).filter(
            Transcription.id == transcription_id
        ).first()
        
        if transcription:
            transcription.status = "FAILED"
            transcription.error_message = str(e)
        
        media = db.query(MediaFile).filter(
            MediaFile.id == media_id
        ).first()
        
        if media:
            media.status = "FAILED"
            media.error_message = str(e)
        
        db.commit()
        raise
        
    finally:
        db.close()


@celery_app.task(name="cleanup_old_files")
def cleanup_old_files():
    """
    Periodic task to cleanup old temporary files
    """
    logger.info("Running cleanup task for old files")
    # Implementation: remove files older than X days
    pass
