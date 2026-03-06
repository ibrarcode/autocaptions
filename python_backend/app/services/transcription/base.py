from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional
from enum import Enum


class STTProvider(str, Enum):
    """Supported Speech-to-Text providers"""
    WHISPER = "whisper"
    ASSEMBLYAI = "assemblyai"
    VOSK = "vosk"
    COQUI = "coqui"


@dataclass
class TranscriptionSegment:
    """Transcription segment result"""
    text: str
    start_time: float
    end_time: float
    confidence: float = 0.0
    speaker: Optional[str] = None


@dataclass
class TranscriptionResult:
    """Transcription service result"""
    text: str
    segments: List[TranscriptionSegment]
    confidence: float
    processing_time: int  # milliseconds
    provider: str


class TranscriptionProvider(ABC):
    """Abstract base class for transcription providers"""

    @abstractmethod
    async def transcribe(self, audio_path: str) -> TranscriptionResult:
        """
        Transcribe audio file
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            TranscriptionResult with text, segments, confidence, and timing
        """
        pass

    @abstractmethod
    def validate_config(self) -> bool:
        """
        Validate provider configuration
        
        Returns:
            True if configuration is valid
        """
        pass
