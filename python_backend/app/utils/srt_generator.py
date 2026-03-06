from typing import List
from app.db.models import Segment


def format_timestamp(seconds: float) -> str:
    """
    Format seconds to SRT timestamp format (HH:MM:SS,mmm)
    
    Args:
        seconds: Time in seconds
        
    Returns:
        Formatted timestamp string
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def generate_srt(segments: List[Segment]) -> str:
    """
    Generate SRT format subtitles
    
    Args:
        segments: List of Segment objects
        
    Returns:
        SRT format string
    """
    srt_content = []
    
    for idx, segment in enumerate(segments, 1):
        srt_content.append(str(idx))
        srt_content.append(
            f"{format_timestamp(segment.start_time)} --> {format_timestamp(segment.end_time)}"
        )
        srt_content.append(segment.text)
        srt_content.append("")  # Blank line between subtitles
    
    return "\n".join(srt_content)


def generate_vtt(segments: List[Segment]) -> str:
    """
    Generate VTT format subtitles
    
    Args:
        segments: List of Segment objects
        
    Returns:
        VTT format string
    """
    vtt_content = ["WEBVTT", ""]
    
    for segment in segments:
        vtt_content.append(
            f"{format_timestamp(segment.start_time)} --> {format_timestamp(segment.end_time)}"
        )
        vtt_content.append(segment.text)
        vtt_content.append("")
    
    return "\n".join(vtt_content)


def generate_json(segments: List[Segment]) -> dict:
    """
    Generate JSON format subtitles
    
    Args:
        segments: List of Segment objects
        
    Returns:
        JSON dict with segments
    """
    return {
        "subtitles": [
            {
                "index": idx,
                "start_time": segment.start_time,
                "end_time": segment.end_time,
                "text": segment.text,
                "confidence": segment.confidence,
            }
            for idx, segment in enumerate(segments, 1)
        ]
    }
