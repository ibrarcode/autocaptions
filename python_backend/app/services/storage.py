import os
import shutil
from pathlib import Path
from typing import Optional, Tuple
from fastapi import UploadFile
from datetime import datetime
from app.core.config import settings
from app.core.logging import get_logger
from app.utils.exceptions import FileError
from app.utils.ffmpeg_helper import extract_audio, get_video_duration, get_video_dimensions

logger = get_logger(__name__)


class StorageService:
    """Service for file storage and management"""

    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.temp_dir = Path(settings.TEMP_DIR)
        self.max_file_size = settings.MAX_FILE_SIZE
        self.allowed_formats = settings.ALLOWED_FORMATS

        # Create directories if they don't exist
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    def validate_file(self, filename: str, file_size: int) -> bool:
        """
        Validate uploaded file
        
        Args:
            filename: Original filename
            file_size: File size in bytes
            
        Returns:
            True if file is valid
            
        Raises:
            FileError: If validation fails
        """
        # Check file size
        if file_size > self.max_file_size:
            raise FileError(
                f"File size exceeds maximum ({file_size} > {self.max_file_size})"
            )

        # Check file extension
        ext = Path(filename).suffix.lower()
        if ext not in self.allowed_formats:
            raise FileError(
                f"File format not allowed: {ext}. Allowed: {', '.join(self.allowed_formats)}"
            )

        return True

    async def save_upload(self, file: UploadFile, user_id: str, project_id: str) -> str:
        """
        Save uploaded file to storage
        
        Args:
            file: Uploaded file
            user_id: User ID
            project_id: Project ID
            
        Returns:
            Path to saved file (relative to upload_dir)
        """
        # Create user/project directory structure
        user_project_dir = self.upload_dir / user_id / project_id
        user_project_dir.mkdir(parents=True, exist_ok=True)

        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        original_name = Path(file.filename).stem
        ext = Path(file.filename).suffix
        filename = f"{original_name}_{timestamp}{ext}"

        file_path = user_project_dir / filename

        try:
            # Save file
            contents = await file.read()
            with open(file_path, "wb") as f:
                f.write(contents)
            
            logger.info(f"File saved: {file_path}")
            
            # Return relative path
            return str(file_path.relative_to(self.upload_dir))
        except Exception as e:
            logger.error(f"Error saving file: {e}")
            raise FileError(f"Failed to save file: {str(e)}")

    def get_full_path(self, relative_path: str) -> Path:
        """Get full path from relative path"""
        return self.upload_dir / relative_path

    async def extract_audio_from_video(
        self, video_path: str, user_id: str
    ) -> Tuple[str, float, Tuple[int, int]]:
        """
        Extract audio from video file
        
        Args:
            video_path: Path to video file (relative to upload_dir)
            user_id: User ID
            
        Returns:
            Tuple of (audio_file_path, duration, (width, height))
            
        Raises:
            FileError: If extraction fails
        """
        full_video_path = self.get_full_path(video_path)

        if not full_video_path.exists():
            raise FileError(f"Video file not found: {video_path}")

        try:
            # Get video metadata
            duration = get_video_duration(str(full_video_path))
            dimensions = get_video_dimensions(str(full_video_path))

            # Extract audio
            audio_dir = self.temp_dir / user_id
            audio_dir.mkdir(parents=True, exist_ok=True)

            audio_filename = f"{full_video_path.stem}_audio.wav"
            audio_path = audio_dir / audio_filename

            extract_audio(str(full_video_path), str(audio_path))

            logger.info(
                f"Audio extracted: {audio_path}, Duration: {duration}s"
            )

            # Return relative path for temp file
            return (
                str(audio_path.relative_to(self.temp_dir)),
                duration,
                dimensions,
            )
        except FileError:
            raise
        except Exception as e:
            logger.error(f"Error extracting audio: {e}")
            raise FileError(f"Failed to extract audio: {str(e)}")

    def save_caption_output(
        self, content: str, user_id: str, project_id: str, filename: str
    ) -> str:
        """
        Save caption output file
        
        Args:
            content: Caption content
            user_id: User ID
            project_id: Project ID
            filename: Output filename
            
        Returns:
            Path to saved file
        """
        output_dir = self.upload_dir / user_id / project_id / "captions"
        output_dir.mkdir(parents=True, exist_ok=True)

        file_path = output_dir / filename

        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            
            logger.info(f"Caption saved: {file_path}")
            return str(file_path.relative_to(self.upload_dir))
        except Exception as e:
            logger.error(f"Error saving caption: {e}")
            raise FileError(f"Failed to save caption: {str(e)}")

    def cleanup_temp_files(self, user_id: str) -> None:
        """
        Clean up temporary files for user
        
        Args:
            user_id: User ID
        """
        try:
            user_temp_dir = self.temp_dir / user_id
            if user_temp_dir.exists():
                shutil.rmtree(user_temp_dir)
                logger.info(f"Cleaned up temp files for user: {user_id}")
        except Exception as e:
            logger.warning(f"Error cleaning up temp files: {e}")

    def get_file_size(self, relative_path: str) -> int:
        """Get file size in bytes"""
        full_path = self.get_full_path(relative_path)
        return full_path.stat().st_size

    def delete_file(self, relative_path: str) -> None:
        """Delete a file"""
        full_path = self.get_full_path(relative_path)
        if full_path.exists():
            full_path.unlink()
            logger.info(f"File deleted: {full_path}")
