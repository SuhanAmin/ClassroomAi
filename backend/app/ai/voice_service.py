"""
Voice Service — Lecturer Voice Synthesis with Voice Cloning
=============================================================
Produces natural-sounding speech that mimics the lecturer's actual voice.

Strategy (in priority order):
1. Voice cloning via Fish Audio API using reference audio (if available)
2. Best-matching neural voice from Edge TTS (fallback)
3. Default male voice (last resort)

Voice cloning pipeline (Fish Audio — free, cloud-based, no GPU needed):
- When a lecture is processed, a 30-second voice sample is auto-extracted
- The sample is uploaded to Fish Audio to create a persistent voice model
- The returned model ID is stored per-class in voice profiles
- During TTS synthesis, if a Fish Audio model exists, it generates
  speech that sounds like the actual lecturer — entirely server-side
- If Fish Audio is unavailable (no API key, network error), falls back
  to Edge TTS

Why Fish Audio instead of Chatterbox TTS?
- Chatterbox requires ~4 GB VRAM (GPU) or very slow CPU inference
- Fish Audio runs in the cloud — no local GPU, no huge model downloads
- Free tier (s2.1-pro-free) is available for development & small projects
- Cloning quality is comparable or better

Speech quality enhancements:
- Text preprocessing for natural pacing (pauses via punctuation)
- Emphasis cues via text restructuring
- Rate/pitch control via Edge TTS parameters
- Sentence-level pacing to sound like teaching, not reading
"""

import os
import re
import json
import logging
import edge_tts
import asyncio
import httpx
from typing import Optional
from app.core.config import settings

try:
    import ormsgpack
except ImportError:
    try:
        import msgpack as ormsgpack
    except ImportError:
        ormsgpack = None

logger = logging.getLogger(__name__)

# ─── Fish Audio API Configuration ───────────────────────────────────────────
FISH_AUDIO_API_KEY = getattr(settings, "FISH_AUDIO_API_KEY", "") or os.environ.get("FISH_AUDIO_API_KEY", "")
FISH_AUDIO_BASE_URL = "https://api.fish.audio"
FISH_AUDIO_MODEL = "s2.1-pro-free"  # Free tier model — no cost

# ─── Voice Catalogue (Edge TTS Fallback) ────────────────────────────────────
# High-quality male neural voices (ordered by preference for matching a
# lecturer's voice)
MALE_VOICES = {
    "en-IN-PrabhatNeural": {"accent": "indian", "quality": "high", "pitch": "medium"},
    "en-US-GuyNeural": {"accent": "american", "quality": "high", "pitch": "medium"},
    "en-US-DavisNeural": {"accent": "american", "quality": "high", "pitch": "low"},
    "en-US-TonyNeural": {"accent": "american", "quality": "high", "pitch": "medium"},
    "en-GB-RyanNeural": {"accent": "british", "quality": "high", "pitch": "medium"},
    "en-AU-WilliamNeural": {"accent": "australian", "quality": "high", "pitch": "medium"},
}

FEMALE_VOICES = {
    "en-IN-NeerjaNeural": {"accent": "indian", "quality": "high"},
    "en-US-JennyNeural": {"accent": "american", "quality": "high"},
    "en-US-AriaNeural": {"accent": "american", "quality": "high"},
    "en-GB-SoniaNeural": {"accent": "british", "quality": "high"},
}

# Default lecturer voice — male, Indian English (best match for typical
# Indian university lecturer). Change this constant to adjust the default.
DEFAULT_LECTURER_VOICE = "en-IN-PrabhatNeural"

# ─── Voice Cloning Reference Store ──────────────────────────────────────────
VOICE_CLONE_DIR = os.path.join(settings.STORAGE_BASE_PATH, "voice_clones")


# ─── Fish Audio Availability Check ──────────────────────────────────────────

def _is_fish_audio_available() -> bool:
    """Check if Fish Audio API key is configured."""
    return bool(FISH_AUDIO_API_KEY)


# ─── Voice Clone Sample Management ──────────────────────────────────────────

def get_voice_clone_path(class_id: str) -> Optional[str]:
    """Return the path to the lecturer's reference audio sample, if one exists."""
    clone_dir = os.path.join(VOICE_CLONE_DIR, class_id)
    if not os.path.isdir(clone_dir):
        return None
    # Look for any supported audio file
    for ext in (".wav", ".mp3", ".webm", ".ogg", ".m4a"):
        for f in os.listdir(clone_dir):
            if f.lower().endswith(ext):
                return os.path.join(clone_dir, f)
    return None


def save_voice_clone_sample(class_id: str, audio_data: bytes, filename: str) -> str:
    """Save a lecturer voice sample for future cloning."""
    clone_dir = os.path.join(VOICE_CLONE_DIR, class_id)
    os.makedirs(clone_dir, exist_ok=True)
    path = os.path.join(clone_dir, filename)
    with open(path, "wb") as f:
        f.write(audio_data)
    logger.info(f"Voice clone sample saved for class {class_id}: {path}")
    return path


def delete_voice_clone_sample(class_id: str) -> bool:
    """Delete all voice clone samples for a class."""
    clone_dir = os.path.join(VOICE_CLONE_DIR, class_id)
    if not os.path.isdir(clone_dir):
        return False
    import shutil
    shutil.rmtree(clone_dir, ignore_errors=True)
    logger.info(f"Voice clone samples deleted for class {class_id}")
    return True


def auto_extract_voice_sample(class_id: str, lecture_audio_path: str) -> Optional[str]:
    """
    Automatically extract a short voice sample from a lecture recording.
    This gives us reference audio for voice cloning without requiring
    manual upload. Extracts the first 30 seconds of clear speech.
    """
    try:
        import subprocess
        clone_dir = os.path.join(VOICE_CLONE_DIR, class_id)
        os.makedirs(clone_dir, exist_ok=True)
        output_path = os.path.join(clone_dir, "auto_sample.wav")

        # Skip if we already have a sample
        if os.path.exists(output_path):
            return output_path

        # Use ffmpeg to extract first 30 seconds as wav
        # (ffmpeg is commonly available; if not, we gracefully copy the whole file as fallback)
        cmd = [
            "ffmpeg", "-y", "-i", lecture_audio_path,
            "-t", "30", "-ar", "16000", "-ac", "1",
            "-acodec", "pcm_s16le", output_path,
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=30)
        if result.returncode == 0 and os.path.exists(output_path):
            logger.info(f"Auto-extracted voice sample for class {class_id}")
            return output_path
        else:
            logger.warning(f"ffmpeg extraction failed or command not found for class {class_id}. Trying fallback copy.")
            # Fallback: copy the entire file to the clone directory
            import shutil
            ext = os.path.splitext(lecture_audio_path)[1]
            fallback_path = os.path.join(clone_dir, f"auto_sample{ext}")
            shutil.copy2(lecture_audio_path, fallback_path)
            logger.info(f"Fallback copy successful: {fallback_path}")
            return fallback_path
    except Exception as e:
        logger.warning(f"Voice sample auto-extraction failed: {e}. Trying simple file copy.")
        try:
            import shutil
            clone_dir = os.path.join(VOICE_CLONE_DIR, class_id)
            os.makedirs(clone_dir, exist_ok=True)
            ext = os.path.splitext(lecture_audio_path)[1]
            fallback_path = os.path.join(clone_dir, f"auto_sample{ext}")
            shutil.copy2(lecture_audio_path, fallback_path)
            logger.info(f"Fallback copy successful after exception: {fallback_path}")
            return fallback_path
        except Exception as e2:
            logger.error(f"Voice sample fallback copy failed: {e2}")
            return None


# ─── Fish Audio Voice Model Management ──────────────────────────────────────

async def create_fish_audio_voice_model(
    class_id: str,
    reference_audio_path: str,
    title: str = "Lecturer Voice",
) -> Optional[str]:
    """
    Upload a voice sample to Fish Audio and create a persistent voice model.
    Returns the model ID (reference_id) on success, or None on failure.
    
    The model ID can be reused for all future TTS requests for this class.
    """
    if not _is_fish_audio_available():
        logger.warning("Fish Audio API key not configured — voice model creation skipped")
        return None

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            with open(reference_audio_path, "rb") as audio_file:
                files = {
                    "voices": (
                        os.path.basename(reference_audio_path),
                        audio_file,
                        "audio/wav",
                    ),
                }
                data = {
                    "type": "tts",
                    "title": title,
                    "description": f"Cloned lecturer voice for class {class_id}",
                    "visibility": "private",
                    "train_mode": "fast",
                }
                
                response = await client.post(
                    f"{FISH_AUDIO_BASE_URL}/model",
                    headers={"Authorization": f"Bearer {FISH_AUDIO_API_KEY}"},
                    files=files,
                    data=data,
                )

            if response.status_code in (200, 201):
                result = response.json()
                model_id = result.get("_id") or result.get("id")
                state = result.get("state", "unknown")
                logger.info(
                    f"Fish Audio voice model created for class {class_id}: "
                    f"model_id={model_id}, state={state}"
                )
                return model_id
            else:
                logger.error(
                    f"Fish Audio model creation failed: "
                    f"status={response.status_code}, body={response.text[:500]}"
                )
                return None
    except Exception as e:
        logger.error(f"Fish Audio model creation error: {e}", exc_info=True)
        return None


async def delete_fish_audio_voice_model(model_id: str) -> bool:
    """Delete a voice model from Fish Audio."""
    if not _is_fish_audio_available() or not model_id:
        return False

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.delete(
                f"{FISH_AUDIO_BASE_URL}/model/{model_id}",
                headers={"Authorization": f"Bearer {FISH_AUDIO_API_KEY}"},
            )
            if response.status_code in (200, 204):
                logger.info(f"Fish Audio voice model deleted: {model_id}")
                return True
            else:
                logger.warning(f"Fish Audio model deletion returned: {response.status_code}")
                return False
    except Exception as e:
        logger.warning(f"Fish Audio model deletion error: {e}")
        return False


# ─── Voice Clone Status ─────────────────────────────────────────────────────

def get_voice_clone_status(class_id: str, db_voice_id: Optional[str] = None) -> dict:
    """
    Get comprehensive voice clone status for a class.
    Returns info about whether cloning is available, sample status, etc.
    """
    clone_path = get_voice_clone_path(class_id)
    profile = get_voice_profile(class_id, db_voice_id=db_voice_id)
    fish_audio_ok = _is_fish_audio_available()
    fish_model_id = profile.get("fish_audio_model_id")

    has_sample = clone_path is not None
    cloning_available = bool((fish_model_id or has_sample) and fish_audio_ok)
    is_active = bool(cloning_available and profile.get("voice_cloning_enabled", True))

    status = {
        "has_voice_sample": has_sample,
        "sample_path": clone_path,
        "fish_audio_available": fish_audio_ok,
        "chatterbox_available": fish_audio_ok,  # Backward compatibility key for frontend UI
        "fish_audio_model_id": fish_model_id,
        "voice_cloning_active": is_active,
        "voice_cloning_enabled": profile.get("voice_cloning_enabled", True),
        "current_mode": "cloned" if is_active else "edge_tts",
        "edge_tts_voice": profile.get("voice_id", db_voice_id or DEFAULT_LECTURER_VOICE),
        "engine": "fish_audio" if is_active else "edge_tts",
    }

    if clone_path:
        try:
            stat = os.stat(clone_path)
            status["sample_size_kb"] = round(stat.st_size / 1024, 1)
            status["sample_filename"] = os.path.basename(clone_path)
        except OSError:
            pass

    return status


# ─── Voice Profile Management ───────────────────────────────────────────────

def get_voice_profile_path(class_id: str) -> str:
    """Path to the voice profile JSON for a class."""
    profiles_dir = os.path.join(settings.STORAGE_BASE_PATH, "voice_profiles")
    os.makedirs(profiles_dir, exist_ok=True)
    return os.path.join(profiles_dir, f"{class_id}.json")


def get_voice_profile(class_id: str, db_voice_id: Optional[str] = None) -> dict:
    """Load or create the voice profile for a class, auto-synchronizing with the DB."""
    path = get_voice_profile_path(class_id)
    data = None
    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                data = json.load(f)
        except (json.JSONDecodeError, IOError):
            pass

    if data is None:
        # Default profile
        data = {
            "voice_id": db_voice_id or DEFAULT_LECTURER_VOICE,
            "rate": "-5%",       # slightly slower for teaching clarity
            "pitch": "+0Hz",     # natural pitch
            "has_clone_sample": False,
            "voice_cloning_enabled": True,  # Enable cloning by default when sample exists
            "fish_audio_model_id": None,    # Fish Audio cloned voice model ID
        }
        save_voice_profile(class_id, data)
        return data

    # Sync database selection with the JSON profile on disk if they mismatch
    if db_voice_id and data.get("voice_id") != db_voice_id:
        data["voice_id"] = db_voice_id
        save_voice_profile(class_id, data)

    return data


def save_voice_profile(class_id: str, profile: dict) -> None:
    path = get_voice_profile_path(class_id)
    with open(path, "w") as f:
        json.dump(profile, f, indent=2)


def select_best_voice(voice_profile_name: Optional[str] = None) -> str:
    """
    Select the best available voice. Prefers the stored profile voice,
    falls back to the default male lecturer voice.
    """
    if voice_profile_name and voice_profile_name in MALE_VOICES:
        return voice_profile_name
    if voice_profile_name and voice_profile_name in FEMALE_VOICES:
        # If the class was configured with a female voice, respect that
        return voice_profile_name
    return DEFAULT_LECTURER_VOICE


# ─── Natural Speech Text Preprocessing ──────────────────────────────────────

def preprocess_for_natural_speech(text: str) -> str:
    """
    Transform text so that Edge TTS reads it with natural pacing and emphasis.
    
    Since Edge TTS does not support custom SSML, we use punctuation and
    text structure to create natural pauses, emphasis, and intonation:
    - Ellipses (...) for thinking pauses
    - Commas for short breaths
    - Periods for sentence-end pauses
    - Question marks for rising intonation
    - Exclamation marks for emphasis
    """
    clean = clean_text_for_speech(text)

    # Split into sentences
    sentences = re.split(r'(?<=[.!?])\s+', clean)
    processed = []

    for i, sentence in enumerate(sentences):
        sentence = sentence.strip()
        if not sentence:
            continue

        # Add a thinking pause before key explanation sentences
        if any(phrase in sentence.lower() for phrase in [
            "so basically", "in other words", "think of it",
            "the key", "the important", "what this means",
            "let me explain", "for example",
        ]):
            sentence = "... " + sentence

        # Add slight pauses around transitional phrases
        for phrase in ["now,", "so,", "however,", "but,", "also,", "right,"]:
            if sentence.lower().startswith(phrase):
                break

        processed.append(sentence)

    # Join with periods to ensure natural pausing between sentences
    result = " ".join(processed)

    # Ensure the text doesn't end abruptly
    if result and not result[-1] in ".!?":
        result += "."

    return result


# ─── Voice Cloning via Fish Audio API ────────────────────────────────────────

async def _synthesize_with_fish_audio(
    text: str,
    fish_model_id: Optional[str],
    output_path: str,
    reference_audio_path: Optional[str] = None,
) -> bool:
    """
    Synthesize text using Fish Audio API with a cloned voice model.
    
    If fish_model_id is provided, uses the persistent cloned voice.
    If only reference_audio_path is provided, uses instant cloning via MessagePack.
    
    Returns True on success.
    """
    if not _is_fish_audio_available():
        return False

    try:
        clean_text = clean_text_for_speech(text)
        if not clean_text.strip():
            return False

        logger.info(
            f"Synthesizing with Fish Audio — model: {fish_model_id or 'instant-clone'}, "
            f"text: {len(clean_text)} chars"
        )

        async with httpx.AsyncClient(timeout=120.0) as client:
            headers = {
                "Authorization": f"Bearer {FISH_AUDIO_API_KEY}",
                "model": FISH_AUDIO_MODEL,
            }

            if fish_model_id:
                # 1. Use persistent model ID
                headers["Content-Type"] = "application/json"
                payload = {
                    "text": clean_text,
                    "format": "mp3",
                    "reference_id": fish_model_id,
                }
                response = await client.post(
                    f"{FISH_AUDIO_BASE_URL}/v1/tts",
                    headers=headers,
                    json=payload,
                )
            elif reference_audio_path and os.path.exists(reference_audio_path) and ormsgpack:
                # 2. Instant zero-shot voice cloning via MessagePack
                headers["Content-Type"] = "application/msgpack"
                with open(reference_audio_path, "rb") as ref_file:
                    ref_data = ref_file.read()

                payload = {
                    "text": clean_text,
                    "references": [
                        {
                            "audio": ref_data,
                            "text": "",
                        }
                    ],
                    "format": "mp3",
                    "latency": "balanced",
                }
                packed = ormsgpack.packb(payload)
                response = await client.post(
                    f"{FISH_AUDIO_BASE_URL}/v1/tts",
                    headers=headers,
                    content=packed,
                )
            else:
                logger.warning("No Fish Audio model ID and no valid reference audio path")
                return False

            if response.status_code == 200:
                # Save the audio stream to file
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                with open(output_path, "wb") as f:
                    f.write(response.content)
                logger.info(f"Fish Audio synthesis complete → {output_path}")
                return True
            else:
                logger.error(
                    f"Fish Audio TTS failed: status={response.status_code}, "
                    f"body={response.text[:500]}"
                )
                return False

    except httpx.TimeoutException:
        logger.error("Fish Audio TTS request timed out")
        return False
    except Exception as e:
        logger.error(f"Fish Audio synthesis failed: {e}", exc_info=True)
        return False


# ─── Auto-Upload Voice to Fish Audio ────────────────────────────────────────

async def ensure_fish_audio_model(class_id: str) -> Optional[str]:
    """
    Ensure a Fish Audio voice model exists for this class.
    If a voice sample exists but hasn't been uploaded yet, upload it now.
    Returns the model_id or None.
    """
    profile = get_voice_profile(class_id)
    existing_model_id = profile.get("fish_audio_model_id")

    # Already have a model
    if existing_model_id:
        return existing_model_id

    # Check if we have a voice sample to upload
    clone_path = get_voice_clone_path(class_id)
    if not clone_path:
        return None

    if not _is_fish_audio_available():
        return None

    # Upload to Fish Audio
    logger.info(f"Uploading voice sample to Fish Audio for class {class_id}")
    model_id = await create_fish_audio_voice_model(
        class_id=class_id,
        reference_audio_path=clone_path,
        title=f"Lecturer Voice — Class {class_id[:8]}",
    )

    if model_id:
        # Save model ID to profile
        profile["fish_audio_model_id"] = model_id
        profile["has_clone_sample"] = True
        save_voice_profile(class_id, profile)
        logger.info(f"Fish Audio model ID saved for class {class_id}: {model_id}")

    return model_id


# ─── Main Synthesis Function ────────────────────────────────────────────────

async def synthesize_text_to_voice(
    text: str,
    voice_profile: str,
    output_path: str,
    class_id: Optional[str] = None,
) -> bool:
    """
    Synthesize text to speech using the lecturer's voice.

    Priority:
    1. Voice cloning via Fish Audio API (if model available & enabled)
    2. Configured voice profile via Edge TTS
    3. Default male lecturer voice (fallback)

    Uses Edge TTS's built-in rate and pitch parameters for prosody control
    when cloning is not available.
    """
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Load class-specific voice profile if available
        profile = {"voice_id": voice_profile, "rate": "-5%", "pitch": "+0Hz"}
        if class_id:
            profile = get_voice_profile(class_id, db_voice_id=voice_profile)

        # ─── Try Voice Cloning First ────────────────────────────────
        voice_cloning_enabled = profile.get("voice_cloning_enabled", True)
        if class_id and voice_cloning_enabled and _is_fish_audio_available():
            clone_path = get_voice_clone_path(class_id)
            fish_model_id = profile.get("fish_audio_model_id")

            # Try to get or create a model if not set yet
            if not fish_model_id and clone_path:
                fish_model_id = await ensure_fish_audio_model(class_id)

            # Synthesize if we have either a model ID or a reference sample
            if fish_model_id or clone_path:
                logger.info(f"Attempting Fish Audio voice cloning for class {class_id} (model={fish_model_id or 'instant'})")
                success = await _synthesize_with_fish_audio(
                    text, fish_model_id, output_path,
                    reference_audio_path=clone_path,
                )
                if success:
                    return True
                logger.warning("Fish Audio cloning failed, falling back to Edge TTS")

        # ─── Edge TTS Fallback ──────────────────────────────────────
        voice = select_best_voice(profile.get("voice_id", voice_profile))
        rate = profile.get("rate", "-5%")
        pitch = profile.get("pitch", "+0Hz")

        # Preprocess text for natural speech patterns
        natural_text = preprocess_for_natural_speech(text)

        logger.info(f"Synthesizing with Edge TTS voice: {voice} (rate={rate}, pitch={pitch}), "
                     f"text length: {len(natural_text)}")

        # Use Edge TTS with rate and pitch parameters
        communicate = edge_tts.Communicate(
            text=natural_text,
            voice=voice,
            rate=rate,
            pitch=pitch,
        )
        await communicate.save(output_path)
        return True

    except Exception as e:
        logger.error(f"Synthesis failed, trying fallback: {e}")
        # Fallback: plain text with default voice
        try:
            clean = clean_text_for_speech(text)
            voice = DEFAULT_LECTURER_VOICE
            communicate = edge_tts.Communicate(text=clean, voice=voice)
            await communicate.save(output_path)
            return True
        except Exception as e2:
            logger.error(f"Fallback synthesis also failed: {e2}", exc_info=True)
            return False


# ─── Text Cleanup ────────────────────────────────────────────────────────────

def clean_text_for_speech(text: str) -> str:
    """
    Clean text formatting, markdown, and citation markers
    to make the speech flow smoothly and naturally.
    """
    # Remove citations like [Source 1], [Source 12]
    text = re.sub(r'\[Source \d+\]', '', text)
    # Remove references to notes/documents the persona should never mention
    text = re.sub(
        r'\b(according to|as stated in|from) (the|our) '
        r'(notes|documents|slides|PDF|transcript|lecture notes)\b',
        '', text, flags=re.IGNORECASE
    )
    # Remove simple markdown markers
    text = text.replace('**', '').replace('__', '').replace('*', '').replace('_', '')
    text = text.replace('`', '')
    # Remove hashtags for titles
    text = re.sub(r'#+\s+', '', text)
    # Replace bullet points
    text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)
    # Replace numbering
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)

    # Add natural connecting words at paragraph breaks
    text = re.sub(r'\n\n+', '. ', text)
    text = re.sub(r'\n+', '. ', text)
    text = re.sub(r'\s+', ' ', text)

    return text.strip()
