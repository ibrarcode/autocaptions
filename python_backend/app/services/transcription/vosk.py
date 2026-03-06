import asyncio
import json
import time
import subprocess
from pathlib import Path
from app.core.config import settings
from app.core.logging import get_logger
from app.services.transcription.base import (
    TranscriptionProvider,
    TranscriptionResult,
    TranscriptionSegment,
)
from app.utils.exceptions import TranscriptionError

logger = get_logger(__name__)


class VoskProvider(TranscriptionProvider):
    """Vosk offline speech-to-text provider"""

    def __init__(self):
        self.model_path = settings.VOSK_MODEL_PATH
        
    def validate_config(self) -> bool:
        """Validate Vosk configuration"""
        try:
            import vosk
            return self.model_path and Path(self.model_path).exists()
        except ImportError:
            logger.error("Vosk package not installed")
            return False

    async def transcribe(self, audio_path: str) -> TranscriptionResult:
        """
        Transcribe audio using Vosk (offline)
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            TranscriptionResult
            
        Raises:
            TranscriptionError: If transcription fails
        """
        try:
            import vosk
            import wave
            
            start_time = time.time()
            
            # Load model
            vosk.SetLogLevel(-1)  # Suppress verbose output
            model = vosk.Model(self.model_path)
            rec = vosk.KaldiRecognizer(model, 16000)
            rec.SetWords(None)
            
            segments = []
            full_text = ""
            partial_text = ""
            segment_start = 0.0
            
            try:
                with wave.open(audio_path, "rb") as wf:
                    # Verify audio format
                    if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != 16000:
                        raise TranscriptionError(
                            "Audio must be mono, 16-bit, 16kHz WAV format"
                        )
                    
                    while True:
                        data = wf.readframes(4000)
                        if len(data) == 0:
                            break
                        
                        if rec.AcceptWaveform(data):
                            result = json.loads(rec.Result())
                            if "result" in result and result["result"]:
                                segment_text = " ".join(
                                    [item["conf"] for item in result["result"] if item.get("conf")]
                                )
                                if partial_text:
                                    segment_text = partial_text + " " + segment_text
                                
                                frame_count = wf.tell()
                                current_time = frame_count / 16000.0
                                
                                if segment_text.strip():
                                    segments.append(
                                        TranscriptionSegment(
                                            text=segment_text.strip(),
                                            start_time=segment_start,
                                            end_time=current_time,
                                            confidence=0.85,  # Vosk doesn't provide confidence
                                        )
                                    )
                                    full_text += segment_text + " "
                                    segment_start = current_time
                                    partial_text = ""
                        else:
                            partial = json.loads(rec.PartialResult())
                            if "partial" in partial:
                                partial_text = partial["partial"]
                    
                    # Process final result
                    final_result = json.loads(rec.FinalResult())
                    if "result" in final_result and final_result["result"]:
                        segment_text = " ".join(
                            [item["conf"] for item in final_result["result"] if item.get("conf")]
                        )
                        if segment_text.strip():
                            frame_count = wf.tell()
                            current_time = frame_count / 16000.0
                            segments.append(
                                TranscriptionSegment(
                                    text=segment_text.strip(),
                                    start_time=segment_start,
                                    end_time=current_time,
                                    confidence=0.85,
                                )
                            )
                            full_text += segment_text
            except Exception as e:
                logger.error(f"Vosk processing error: {e}")
                raise
            
            processing_time = int((time.time() - start_time) * 1000)
            full_text = full_text.strip()
            
            if not segments:
                segments = [
                    TranscriptionSegment(
                        text=full_text,
                        start_time=0.0,
                        end_time=0.0,
                        confidence=0.85,
                    )
                ]
            
            return TranscriptionResult(
                text=full_text,
                segments=segments,
                confidence=0.85,  # Vosk doesn't provide confidence
                processing_time=processing_time,
                provider="vosk",
            )
        except Exception as e:
            logger.error(f"Vosk transcription error: {e}")
            raise TranscriptionError(f"Vosk transcription failed: {str(e)}")
