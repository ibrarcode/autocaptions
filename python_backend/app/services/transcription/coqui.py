import asyncio
import subprocess
import json
import time
from app.core.config import settings
from app.core.logging import get_logger
from app.services.transcription.base import (
    TranscriptionProvider,
    TranscriptionResult,
    TranscriptionSegment,
)
from app.utils.exceptions import TranscriptionError

logger = get_logger(__name__)


class CoquiProvider(TranscriptionProvider):
    """Coqui STT (open-source) transcription provider"""

    def validate_config(self) -> bool:
        """Validate Coqui configuration"""
        try:
            subprocess.run(
                ["coqui-stt", "--help"],
                capture_output=True,
                timeout=10,
            )
            return True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            logger.error("Coqui STT not found in PATH")
            return False

    async def transcribe(self, audio_path: str) -> TranscriptionResult:
        """
        Transcribe audio using Coqui STT
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            TranscriptionResult
            
        Raises:
            TranscriptionError: If transcription fails
        """
        try:
            start_time = time.time()
            
            # Run Coqui STT
            cmd = [
                "coqui-stt",
                "--audio", audio_path,
                "--extended", "true",  # Get extended output with timing
            ]
            
            result = await asyncio.to_thread(
                subprocess.run,
                cmd,
                capture_output=True,
                text=True,
                timeout=3600,
            )
            
            if result.returncode != 0:
                raise TranscriptionError(f"Coqui STT error: {result.stderr}")
            
            processing_time = int((time.time() - start_time) * 1000)
            
            # Parse output
            output = result.stdout.strip()
            text = output
            
            # Coqui doesn't provide detailed segment timing by default
            # Create a single segment for the entire transcription
            segments = [
                TranscriptionSegment(
                    text=text,
                    start_time=0.0,
                    end_time=0.0,
                    confidence=0.8,  # Coqui doesn't provide per-word confidence
                )
            ]
            
            return TranscriptionResult(
                text=text,
                segments=segments,
                confidence=0.8,
                processing_time=processing_time,
                provider="coqui",
            )
        except asyncio.TimeoutError:
            raise TranscriptionError("Coqui transcription timed out")
        except Exception as e:
            logger.error(f"Coqui transcription error: {e}")
            raise TranscriptionError(f"Coqui transcription failed: {str(e)}")
