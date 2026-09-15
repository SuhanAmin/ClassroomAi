import os
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# ─── Cached Whisper model (loaded once, reused) ─────────────────────────────
_whisper_model = None
_whisper_model_size = None


def _get_whisper_model(model_size: str = "base"):
    """Load and cache the Whisper model. Only loads from disk once."""
    global _whisper_model, _whisper_model_size
    if _whisper_model is None or _whisper_model_size != model_size:
        logger.info(f"Loading Whisper model '{model_size}' (one-time)...")
        from faster_whisper import WhisperModel
        _whisper_model = WhisperModel(model_size, device="cpu", compute_type="int8")
        _whisper_model_size = model_size
        logger.info(f"Whisper model '{model_size}' loaded successfully")
    return _whisper_model


def transcribe_audio(audio_path: str, model_size: str = "base") -> Dict[str, Any]:
    """
    Transcribe audio using faster-whisper.
    Returns: {text, segments, language, duration}
    
    Note: This is CPU-bound blocking code. It MUST be run in a thread pool
    (not on the async event loop) to avoid freezing the server.
    """
    model = _get_whisper_model(model_size)

    segments_list, info = model.transcribe(
        audio_path,
        beam_size=5,
        language=None,  # Auto-detect
        vad_filter=True,  # Voice Activity Detection
    )

    # Collect all segments
    segments = []
    full_text = ""
    for segment in segments_list:
        segments.append({
            "start": segment.start,
            "end": segment.end,
            "text": segment.text.strip(),
        })
        full_text += segment.text

    return {
        "text": full_text.strip(),
        "segments": segments,
        "language": info.language if info else None,
        "duration": info.duration if info else None,
    }
