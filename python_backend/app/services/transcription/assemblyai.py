import asyncio
import time
import requests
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

ASSEMBLYAI_API_URL = "https://api.assemblyai.com/v2"


class AssemblyAIProvider(TranscriptionProvider):
    """AssemblyAI transcription provider"""

    def __init__(self):
        self.api_key = settings.ASSEMBLYAI_API_KEY
        self.headers = {
            "Authorization": self.api_key,
            "Content-Type": "application/json",
        }

    def validate_config(self) -> bool:
        """Validate AssemblyAI configuration"""
        return self.api_key is not None and len(self.api_key) > 0

    async def transcribe(self, audio_path: str) -> TranscriptionResult:
        """
        Transcribe audio using AssemblyAI
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            TranscriptionResult
            
        Raises:
            TranscriptionError: If transcription fails
        """
        try:
            start_time = time.time()
            
            # Upload audio file
            upload_url = await self._upload_audio(audio_path)
            logger.info(f"Audio uploaded to AssemblyAI: {upload_url}")
            
            # Submit transcription job
            transcript_id = await self._submit_transcription(upload_url)
            logger.info(f"Transcription job submitted: {transcript_id}")
            
            # Poll for completion
            transcript = await self._poll_transcription(transcript_id)
            logger.info(f"Transcription completed: {transcript_id}")
            
            processing_time = int((time.time() - start_time) * 1000)
            
            # Parse response
            text = transcript.get("text", "")
            
            segments = []
            if "words" in transcript:
                for word in transcript["words"]:
                    # Group words into segments (AssemblyAI provides word-level timing)
                    segments.append(
                        TranscriptionSegment(
                            text=word.get("text", ""),
                            start_time=word.get("start", 0) / 1000.0,  # Convert ms to seconds
                            end_time=word.get("end", 0) / 1000.0,
                            confidence=word.get("confidence", 0.0),
                        )
                    )
            
            # Merge consecutive words into sentence-level segments
            if segments:
                merged_segments = self._merge_segments(segments)
            else:
                merged_segments = [
                    TranscriptionSegment(
                        text=text,
                        start_time=0.0,
                        end_time=0.0,
                        confidence=0.9,
                    )
                ]
            
            return TranscriptionResult(
                text=text,
                segments=merged_segments,
                confidence=sum(s.confidence for s in merged_segments) / len(merged_segments) if merged_segments else 0.0,
                processing_time=processing_time,
                provider="assemblyai",
            )
        except Exception as e:
            logger.error(f"AssemblyAI transcription error: {e}")
            raise TranscriptionError(f"AssemblyAI transcription failed: {str(e)}")

    async def _upload_audio(self, audio_path: str) -> str:
        """Upload audio file to AssemblyAI"""
        with open(audio_path, "rb") as f:
            response = await asyncio.to_thread(
                requests.post,
                f"{ASSEMBLYAI_API_URL}/upload",
                headers={"Authorization": self.api_key},
                data=f,
            )
        
        if response.status_code != 200:
            raise TranscriptionError(f"Audio upload failed: {response.text}")
        
        return response.json().get("upload_url")

    async def _submit_transcription(self, upload_url: str) -> str:
        """Submit transcription job to AssemblyAI"""
        payload = {
            "audio_url": upload_url,
            "language_code": "en",
        }
        
        response = await asyncio.to_thread(
            requests.post,
            f"{ASSEMBLYAI_API_URL}/transcript",
            headers=self.headers,
            json=payload,
        )
        
        if response.status_code != 200:
            raise TranscriptionError(f"Transcription submission failed: {response.text}")
        
        return response.json().get("id")

    async def _poll_transcription(self, transcript_id: str, max_attempts: int = 120) -> dict:
        """Poll for transcription completion"""
        for attempt in range(max_attempts):
            response = await asyncio.to_thread(
                requests.get,
                f"{ASSEMBLYAI_API_URL}/transcript/{transcript_id}",
                headers=self.headers,
            )
            
            if response.status_code != 200:
                raise TranscriptionError(f"Transcription polling failed: {response.text}")
            
            result = response.json()
            status = result.get("status")
            
            if status == "completed":
                return result
            elif status == "failed":
                raise TranscriptionError(f"Transcription failed: {result.get('error')}")
            
            # Wait 5 seconds before next poll
            await asyncio.sleep(5)
        
        raise TranscriptionError("Transcription polling timeout")

    def _merge_segments(self, word_segments: list, words_per_segment: int = 10) -> list:
        """Merge word-level segments into sentence-level segments"""
        merged = []
        current_segment = None
        word_count = 0
        
        for word_seg in word_segments:
            if current_segment is None:
                current_segment = {
                    "text": word_seg.text,
                    "start_time": word_seg.start_time,
                    "confidence": word_seg.confidence,
                }
                word_count = 1
            else:
                current_segment["text"] += " " + word_seg.text
                current_segment["confidence"] = (
                    current_segment["confidence"] + word_seg.confidence
                ) / 2
                word_count += 1
            
            if word_count >= words_per_segment or word_seg.text.endswith((".", "!", "?")):
                current_segment["end_time"] = word_seg.end_time
                merged.append(
                    TranscriptionSegment(
                        text=current_segment["text"],
                        start_time=current_segment["start_time"],
                        end_time=current_segment["end_time"],
                        confidence=current_segment["confidence"],
                    )
                )
                current_segment = None
                word_count = 0
        
        if current_segment is not None:
            current_segment["end_time"] = word_segments[-1].end_time
            merged.append(
                TranscriptionSegment(
                    text=current_segment["text"],
                    start_time=current_segment["start_time"],
                    end_time=current_segment["end_time"],
                    confidence=current_segment["confidence"],
                )
            )
        
        return merged
