import os
import subprocess
from datetime import datetime
from typing import Tuple, Optional
from app.core.logging import get_logger
from app.utils.exceptions import FileError

logger = get_logger(__name__)


def get_video_duration(video_path: str) -> float:
    """
    Get duration of video file using ffprobe
    
    Args:
        video_path: Path to video file
        
    Returns:
        Duration in seconds
        
    Raises:
        FileError: If file doesn't exist or ffprobe fails
    """
    if not os.path.exists(video_path):
        raise FileError(f"Video file not found: {video_path}")

    try:
        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1:noescapedb=1",
            video_path,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode != 0:
            raise FileError(f"FFprobe error: {result.stderr}")
        return float(result.stdout.strip())
    except subprocess.TimeoutExpired:
        raise FileError("Video duration check timed out")
    except ValueError:
        raise FileError("Could not parse video duration")
    except Exception as e:
        logger.error(f"Error getting video duration: {e}")
        raise FileError(f"Failed to get video duration: {str(e)}")


def get_video_dimensions(video_path: str) -> Tuple[int, int]:
    """
    Get video dimensions (width, height)
    
    Args:
        video_path: Path to video file
        
    Returns:
        Tuple of (width, height)
        
    Raises:
        FileError: If ffprobe fails
    """
    if not os.path.exists(video_path):
        raise FileError(f"Video file not found: {video_path}")

    try:
        cmd = [
            "ffprobe",
            "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height",
            "-of", "csv=s=x:p=0",
            video_path,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode != 0:
            raise FileError(f"FFprobe error: {result.stderr}")
        
        dimensions = result.stdout.strip().split('x')
        if len(dimensions) != 2:
            raise FileError("Could not parse video dimensions")
        
        return (int(dimensions[0]), int(dimensions[1]))
    except subprocess.TimeoutExpired:
        raise FileError("Video dimension check timed out")
    except Exception as e:
        logger.error(f"Error getting video dimensions: {e}")
        raise FileError(f"Failed to get video dimensions: {str(e)}")


def extract_audio(video_path: str, output_path: str) -> None:
    """
    Extract audio from video file
    
    Args:
        video_path: Path to input video file
        output_path: Path to output audio file
        
    Raises:
        FileError: If extraction fails
    """
    if not os.path.exists(video_path):
        raise FileError(f"Video file not found: {video_path}")

    # Create output directory
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    try:
        cmd = [
            "ffmpeg",
            "-i", video_path,
            "-q:a", "0",  # Best quality
            "-map", "a",  # Map only audio stream
            "-ac", "1",   # Mono
            "-ar", "16000",  # 16kHz for speech recognition
            "-vn",  # No video
            output_path,
            "-y",   # Overwrite output
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
        if result.returncode != 0:
            raise FileError(f"FFmpeg error: {result.stderr}")
        
        if not os.path.exists(output_path):
            raise FileError("Audio extraction resulted in no output file")
        
        logger.info(f"Audio extracted successfully: {output_path}")
    except subprocess.TimeoutExpired:
        raise FileError("Audio extraction timed out")
    except Exception as e:
        logger.error(f"Error extracting audio: {e}")
        raise FileError(f"Failed to extract audio: {str(e)}")


def cleanup_file(file_path: str) -> None:
    """
    Delete a file safely
    
    Args:
        file_path: Path to file to delete
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"File deleted: {file_path}")
    except Exception as e:
        logger.warning(f"Failed to delete file {file_path}: {e}")
