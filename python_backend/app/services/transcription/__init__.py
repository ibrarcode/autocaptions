from typing import Optional
from app.core.config import settings
from app.core.logging import get_logger
from app.services.transcription.base import (
    TranscriptionProvider,
    TranscriptionResult,
    STTProvider,
)
from app.services.transcription.whisper import WhisperProvider
from app.services.transcription.assemblyai import AssemblyAIProvider
from app.services.transcription.vosk import VoskProvider
from app.services.transcription.coqui import CoquiProvider
from app.utils.exceptions import TranscriptionError

logger = get_logger(__name__)


class TranscriptionService:
    """Service for coordinating transcription across multiple providers"""

    def __init__(self):
        self.providers = {
            STTProvider.WHISPER: WhisperProvider(),
            STTProvider.ASSEMBLYAI: AssemblyAIProvider(),
            STTProvider.VOSK: VoskProvider(),
            STTProvider.COQUI: CoquiProvider(),
        }

    async def transcribe(
        self,
        audio_path: str,
        provider: Optional[STTProvider] = None,
    ) -> TranscriptionResult:
        """
        Transcribe audio using specified provider (or default)
        
        Args:
            audio_path: Path to audio file
            provider: STT provider to use (defaults to settings.STT_PROVIDER)
            
        Returns:
            TranscriptionResult
            
        Raises:
            TranscriptionError: If no valid provider found or transcription fails
        """
        if provider is None:
            provider = settings.STT_PROVIDER
        
        if provider not in self.providers:
            raise TranscriptionError(f"Unknown provider: {provider}")
        
        transcription_provider = self.providers[provider]
        
        if not transcription_provider.validate_config():
            raise TranscriptionError(f"Provider {provider} is not properly configured")
        
        logger.info(f"Starting transcription with {provider} provider")
        return await transcription_provider.transcribe(audio_path)

    def get_available_providers(self) -> dict:
        """Get available providers and their configuration status"""
        return {
            name.value: provider.validate_config()
            for name, provider in self.providers.items()
        }
