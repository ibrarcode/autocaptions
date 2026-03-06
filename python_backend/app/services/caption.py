from typing import List, Optional
from datetime import datetime
from app.core.logging import get_logger
from app.db.models import Template, Segment
from app.services.transcription.base import TranscriptionSegment
from app.utils.exceptions import NotFoundError
from app.utils.srt_generator import generate_srt, generate_vtt, generate_json
import json

logger = get_logger(__name__)


class CaptionTemplate:
    """Caption template with application logic"""

    def __init__(self, name: str, pattern: str):
        self.name = name
        self.pattern = pattern

    def apply(self, text: str, segments: List[TranscriptionSegment] = None) -> str:
        """
        Apply template pattern to text
        
        Args:
            text: Full transcription text
            segments: Optional list of segments
            
        Returns:
            Formatted caption text
        """
        if self.pattern == "bold":
            return self._bold_template(text)
        elif self.pattern == "story_arc":
            return self._story_arc_template(text)
        elif self.pattern == "reaction":
            return self._reaction_template(text)
        elif self.pattern == "educational":
            return self._educational_template(text)
        elif self.pattern == "minimal":
            return self._minimal_template(text)
        else:
            return text

    def _bold_template(self, text: str) -> str:
        """Bold personality template"""
        # Split into sentences and capitalize/emphasize key words
        sentences = text.split(".")
        enhanced = []
        
        for i, sentence in enumerate(sentences):
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # Capitalize first letter of each sentence
            words = sentence.split()
            if words:
                words[0] = words[0].upper()
                sentence = " ".join(words)
            
            # Add emphasis markers for short sentences
            if len(words) <= 5:
                sentence = f"✨ {sentence} ✨"
            
            enhanced.append(sentence)
        
        return ". ".join(enhanced) + "."

    def _story_arc_template(self, text: str) -> str:
        """Story arc template"""
        # Divide into beginning, middle, end
        words = text.split()
        if len(words) < 10:
            return text
        
        third = len(words) // 3
        beginning = " ".join(words[:third])
        middle = " ".join(words[third : 2 * third])
        end = " ".join(words[2 * third :])
        
        return f"""📖 {beginning}...

🎬 {middle}...

✨ {end}"""

    def _reaction_template(self, text: str) -> str:
        """Reaction template"""
        # Add emojis and reactions throughout
        sentences = text.split(".")
        reactions = ["🤔", "😍", "🎉", "😱", "👏", "🔥"]
        enhanced = []
        
        for i, sentence in enumerate(sentences):
            sentence = sentence.strip()
            if sentence:
                reaction = reactions[i % len(reactions)]
                enhanced.append(f"{reaction} {sentence}")
        
        return ". ".join(enhanced) + "."

    def _educational_template(self, text: str) -> str:
        """Educational template"""
        sentences = text.split(".")
        enhanced = ["📚 Key Points:", ""]
        
        for i, sentence in enumerate(sentences, 1):
            sentence = sentence.strip()
            if sentence:
                enhanced.append(f"{i}️⃣ {sentence}")
        
        return "\n".join(enhanced)

    def _minimal_template(self, text: str) -> str:
        """Minimal template"""
        # Just use original text, clean up whitespace
        return " ".join(text.split())


class CaptionService:
    """Service for caption generation and formatting"""

    def __init__(self):
        self.templates = {
            "bold": CaptionTemplate("Bold Personality", "bold"),
            "story_arc": CaptionTemplate("Story Arc", "story_arc"),
            "reaction": CaptionTemplate("Reaction", "reaction"),
            "educational": CaptionTemplate("Educational", "educational"),
            "minimal": CaptionTemplate("Minimal", "minimal"),
        }

    def get_template(self, template_name: str) -> CaptionTemplate:
        """Get template by name"""
        if template_name not in self.templates:
            raise NotFoundError(f"Template '{template_name}' not found")
        return self.templates[template_name]

    def apply_template(
        self,
        text: str,
        template_name: str,
        segments: List[TranscriptionSegment] = None,
    ) -> str:
        """
        Apply a template to caption text
        
        Args:
            text: Full transcription text
            template_name: Name of template to apply
            segments: Optional segment list
            
        Returns:
            Formatted caption text
        """
        template = self.get_template(template_name)
        return template.apply(text, segments)

    def generate_subtitles(
        self,
        segments: List[TranscriptionSegment],
        format: str = "srt",
    ) -> str:
        """
        Generate subtitle file in specified format
        
        Args:
            segments: List of transcription segments
            format: Output format (srt, vtt, json)
            
        Returns:
            Formatted subtitle content
        """
        if format == "srt":
            return generate_srt(segments)
        elif format == "vtt":
            return generate_vtt(segments)
        elif format == "json":
            return json.dumps(generate_json(segments), indent=2)
        else:
            raise ValueError(f"Unknown subtitle format: {format}")

    def get_default_templates(self) -> dict:
        """Get list of available default templates"""
        return {
            name: {
                "name": template.name,
                "pattern": template.pattern,
            }
            for name, template in self.templates.items()
        }
