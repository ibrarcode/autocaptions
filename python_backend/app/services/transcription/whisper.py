import asyncio
import json
import time
from typing import Optional
from app.core.config import settings
from app.core.logging import get_logger
from app.services.transcription.base import (
    TranscriptionProvider,
    TranscriptionResult,
    TranscriptionSegment,
)
from app.utils.exceptions import TranscriptionError

logger = get_logger(__name__)


class WhisperProvider(TranscriptionProvider):
    """OpenAI Whisper transcription provider"""

    def __init__(self):
        self.model = settings.WHISPER_MODEL
        try:
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        except ImportError:
            logger.error("OpenAI package not installed")
            self.client = None
        
    def validate_config(self) -> bool:
        """Validate Whisper configuration"""
        return self.client is not None and settings.OPENAI_API_KEY is not None

    async def transcribe(self, audio_path: str) -> TranscriptionResult:
        """
        Transcribe audio using OpenAI Whisper
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            TranscriptionResult
            
        Raises:
            TranscriptionError: If transcription fails
        """
        if not self.client:
            raise TranscriptionError("OpenAI client not initialized")
        
        try:
            start_time = time.time()
            
            with open(audio_path, "rb") as audio_file:
                transcript = await asyncio.to_thread(
                    lambda: self.client.audio.transcriptions.create(
                        model=self.model,
                        file=audio_file,
                        language="en",
                        response_format="verbose_json",
                    )
                )
            
            processing_time = int((time.time() - start_time) * 1000)
            
            # Parse Whisper response
            text = transcript.text
            
            segments = []
            if hasattr(transcript, 'segments') and transcript.segments:
                for seg in transcript.segments:
                    segments.append(
                        TranscriptionSegment(
                            text=seg.get("text", "").strip(),
                            start_time=seg.get("start", 0.0),
                            end_time=seg.get("end", 0.0),
                            confidence=seg.get("confidence", 0.0) or 0.9,
                        )
                    )
            else:
                # Fallback: create single segment if no segments available
                segments = [
                    TranscriptionSegment(
                        text=text,
                        start_time=0.0,
                        end_time=0.0,
                        confidence=0.9,
                    )
                ]
            
            return TranscriptionResult(
                text=text,
                segments=segments,
                confidence=sum(s.confidence for s in segments) / len(segments) if segments else 0.0,
                processing_time=processing_time,
                provider="whisper",
            )
        except Exception as e:
            logger.error(f"Whisper transcription error: {e}")
            raise TranscriptionError(f"Whisper transcription failed: {str(e)}")
