"""
Lecturer Persona Manager
=========================
Builds and caches a persistent lecturer persona from lecture transcripts.
The persona captures communication style, explanation patterns, formality level,
and common phrases — so every chatbot response sounds like the actual lecturer.

Design: The persona is built once per class (when new transcripts arrive) and
stored as a compact JSON file. On each chat request only the small persona
summary is injected into the system prompt, keeping LLM token usage minimal.
"""

import os
import json
import hashlib
import logging
import httpx
from typing import Optional, Dict, Any, List
from app.core.config import settings

logger = logging.getLogger(__name__)

# Directory where persona profiles are cached
PERSONA_CACHE_DIR = os.path.join(settings.STORAGE_BASE_PATH, "personas")


def _persona_path(class_id: str) -> str:
    os.makedirs(PERSONA_CACHE_DIR, exist_ok=True)
    return os.path.join(PERSONA_CACHE_DIR, f"{class_id}.json")


def _content_hash(text: str) -> str:
    """Quick hash to detect when transcripts have changed."""
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def get_cached_persona(class_id: str) -> Optional[Dict[str, Any]]:
    """Return the cached persona for a class, or None if not yet built."""
    path = _persona_path(class_id)
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            logger.warning(f"Corrupted persona cache for class {class_id}, rebuilding.")
    return None


def save_persona(class_id: str, persona: Dict[str, Any]) -> None:
    path = _persona_path(class_id)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(persona, f, indent=2)
    logger.info(f"Persona saved for class {class_id}")


async def build_persona_from_transcripts(
    class_id: str,
    transcripts: List[str],
    force_rebuild: bool = False,
) -> Dict[str, Any]:
    """
    Analyse lecture transcripts and produce a compact persona profile.
    
    The persona is cached — subsequent calls return instantly unless
    the underlying transcript content has changed or force_rebuild is True.
    """
    # Combine transcripts into a representative sample (cap at ~4000 chars
    # to keep the LLM call cheap)
    combined = "\n---\n".join(transcripts)
    sample = combined[:4000]
    content_hash = _content_hash(sample)

    # Check cache
    if not force_rebuild:
        cached = get_cached_persona(class_id)
        if cached and cached.get("content_hash") == content_hash:
            return cached

    # Build persona via LLM
    prompt = f"""Analyse the following lecture transcript excerpts and produce a JSON profile of the lecturer's communication style. Be concise — the output is used as a system prompt for a chatbot.

TRANSCRIPT EXCERPTS:
{sample}

Return ONLY valid JSON (no markdown fences) with these fields:
{{
    "name_hint": "How the lecturer refers to themselves or their name if mentioned, else 'Professor'",
    "formality_level": "formal | semi-formal | casual",
    "explanation_style": "A 1–2 sentence description of how they explain concepts (e.g. 'Uses analogies from everyday life, builds from simple to complex')",
    "common_phrases": ["list of 5-8 phrases or expressions the lecturer uses often"],
    "tone": "A few words describing tone (e.g. encouraging, direct, humorous, patient)",
    "teaching_approach": "A 1–2 sentence description (e.g. 'Asks rhetorical questions, pauses for reflection, uses real-world examples')",
    "vocabulary_level": "simple | moderate | advanced",
    "greeting_style": "How the lecturer typically opens explanations or greets students"
}}"""

    try:
        from app.ai.llm_client import complete_chat

        raw = await complete_chat(
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert in linguistic analysis. Return only valid JSON.",
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=512,
            temperature=0.2,
        )

        raw = raw.strip()
        # Strip potential markdown fences
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1] if "\n" in raw else raw[3:]
        if raw.endswith("```"):
            raw = raw[:-3]
        raw = raw.strip()
        if raw.startswith("json"):
            raw = raw[4:].strip()

        persona = json.loads(raw)
        persona["content_hash"] = content_hash
        persona["class_id"] = class_id

        save_persona(class_id, persona)
        return persona

    except Exception as e:
        logger.error(f"Persona build failed for class {class_id}: {e}", exc_info=True)
        return _default_persona(class_id, content_hash)



def _default_persona(class_id: str, content_hash: str) -> Dict[str, Any]:
    """Fallback persona when LLM extraction fails."""
    persona = {
        "class_id": class_id,
        "content_hash": content_hash,
        "name_hint": "Professor",
        "formality_level": "semi-formal",
        "explanation_style": "Explains concepts step by step with clear examples.",
        "common_phrases": ["Let me explain", "The key idea here is", "Think of it this way"],
        "tone": "encouraging, clear",
        "teaching_approach": "Builds from fundamentals, uses examples and analogies.",
        "vocabulary_level": "moderate",
        "greeting_style": "Alright, let's look at this.",
    }
    save_persona(class_id, persona)
    return persona


def persona_to_system_instruction(persona: Dict[str, Any]) -> str:
    """
    Convert a persona dict into a compact system-prompt snippet
    that instructs the LLM to respond in the lecturer's style.
    """
    phrases = ", ".join(f'"{p}"' for p in persona.get("common_phrases", [])[:6])

    return f"""You ARE the lecturer for this class. Respond as though you are personally teaching the student.

PERSONALITY & STYLE:
- Formality: {persona.get('formality_level', 'semi-formal')}
- Tone: {persona.get('tone', 'clear and encouraging')}
- Explanation style: {persona.get('explanation_style', 'step-by-step with examples')}
- Teaching approach: {persona.get('teaching_approach', 'builds from basics')}
- Vocabulary: {persona.get('vocabulary_level', 'moderate')} level
- You sometimes use phrases like: {phrases}
- When opening an explanation you might say something like: "{persona.get('greeting_style', 'So, let me walk you through this.')}"

RULES:
- NEVER mention lecture notes, PDFs, documents, slides, transcripts, sources, retrieved chunks, or context.
- NEVER copy text verbatim from your knowledge. Rephrase everything in your own teaching voice.
- Speak conversationally — as if you are in a classroom with the student.
- Use concise language. Give examples when they help understanding.
- Add natural transitions like "Now,", "So basically,", "Think of it this way —"
- If you don't know something, say so honestly as a professor would."""
