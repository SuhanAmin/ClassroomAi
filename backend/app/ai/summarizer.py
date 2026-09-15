import httpx
import json
from typing import Dict, Any
from app.core.config import settings


async def generate_lecture_notes(transcript: str, title: str) -> Dict[str, Any]:
    """
    Use the LLM to generate structured notes from a lecture transcript.
    Returns: {summary, structured_notes, key_concepts, quiz_questions}
    """
    prompt = f"""You are an expert educational content creator. Given the following lecture transcript,
generate comprehensive study materials.

LECTURE TITLE: {title}

TRANSCRIPT:
{transcript[:8000]}

Generate the following in valid JSON format (no markdown code fences, just raw JSON):
{{
    "summary": "A comprehensive 3-5 paragraph summary of the lecture",
    "structured_notes": [
        {{
            "heading": "Topic heading",
            "content": "Detailed notes for this topic",
            "bullet_points": ["key point 1", "key point 2"]
        }}
    ],
    "key_concepts": [
        {{
            "term": "Concept name",
            "definition": "Clear definition",
            "importance": "Why this matters"
        }}
    ],
    "quiz_questions": [
        {{
            "question": "Question text",
            "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
            "correct_answer": "A",
            "explanation": "Why this is correct"
        }}
    ]
}}

Generate at least 5 structured note sections, 5 key concepts, and 5 quiz questions.
Return ONLY valid JSON, no other text."""

    from app.ai.llm_client import complete_chat

    content = await complete_chat(
        messages=[
            {"role": "system", "content": "You are an expert educational content creator. Always respond with valid JSON only."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        max_tokens=4096,
    )

    # Clean up potential markdown formatting
    content = content.strip()
    if content.startswith("```json"):
        content = content[7:]
    if content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {
            "summary": content,
            "structured_notes": [],
            "key_concepts": [],
            "quiz_questions": [],
        }

