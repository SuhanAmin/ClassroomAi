"""
RAG Engine — Retrieval-Augmented Generation with Lecturer Persona
==================================================================
Retrieves relevant lecture knowledge, then generates a response in the
lecturer's authentic voice. Retrieved content is treated as *knowledge*
(not to be copied verbatim) and the persona system prompt ensures the
answer sounds like the lecturer explaining concepts to a student.
"""

import httpx
import logging
from typing import List, Dict, Any, Optional
from app.core.config import settings
from app.ai.embeddings import generate_query_embedding
from app.ai.vector_store.factory import get_vector_store
from app.ai.persona_manager import (
    get_cached_persona,
    persona_to_system_instruction,
)

logger = logging.getLogger(__name__)


class RAGEngine:
    """Retrieval-Augmented Generation engine with class isolation and lecturer persona."""

    def __init__(self):
        self.vector_store = get_vector_store()
        self.api_key = settings.LLM_API_KEY
        self.base_url = settings.LLM_BASE_URL
        self.model = settings.LLM_MODEL

    async def query(
        self,
        class_id,
        question: str,
        chat_history: Optional[List[tuple]] = None,
        top_k: int = 5,
    ) -> Dict[str, Any]:
        """Query the RAG engine for a class-specific answer in the lecturer's style."""
        class_id_str = str(class_id)

        # 1. Generate query embedding
        query_embedding = generate_query_embedding(question)

        # 2. Retrieve relevant chunks (class-isolated)
        results = self.vector_store.search(class_id_str, query_embedding, top_k=top_k)

        # 3. Build knowledge context — presented as background knowledge,
        #    NOT as sources to be cited or copied
        knowledge_parts = []
        internal_refs = []  # kept internally for debugging, never shown to student
        for i, result in enumerate(results):
            knowledge_parts.append(result["text"])
            internal_refs.append({
                "index": i + 1,
                "text": result["text"][:200],
                "source_type": result.get("source_type", "unknown"),
                "source_id": result.get("source_id", ""),
                "score": result.get("score", 0),
            })

        knowledge_block = "\n\n".join(knowledge_parts) if knowledge_parts else ""

        # 4. Build conversation history (compact)
        history_text = ""
        if chat_history:
            for role, content in chat_history[-5:]:  # Last 5 exchanges
                history_text += f"\n{role.upper()}: {content}"

        # 5. Load lecturer persona (cached, lightweight)
        persona = get_cached_persona(class_id_str)
        if persona:
            persona_instruction = persona_to_system_instruction(persona)
        else:
            persona_instruction = self._default_system_prompt()

        # 6. Build the prompt — knowledge is injected as background, not as
        #    "sources" to quote from
        system_prompt = persona_instruction

        user_prompt = self._build_user_prompt(
            knowledge_block=knowledge_block,
            history_text=history_text,
            question=question,
        )

        # 7. Call LLM
        answer = await self._call_llm(system_prompt, user_prompt)

        return {
            "answer": answer,
            "citations": internal_refs,  # kept for internal analytics only
            "sources_used": len(results),
        }

    # --------------------------------------------------------------------- #
    # Prompt construction
    # --------------------------------------------------------------------- #

    @staticmethod
    def _build_user_prompt(
        knowledge_block: str,
        history_text: str,
        question: str,
    ) -> str:
        """
        Construct the user prompt. The knowledge block is presented as
        'things you know about the topic' — NOT as documents to cite.
        """
        parts = []

        if knowledge_block:
            parts.append(
                "Here is what you know about the topic from your own lectures "
                "and teaching materials. Use this knowledge to inform your "
                "answer, but rephrase everything in your own words. Do NOT "
                "copy any of this text verbatim:\n\n"
                f"{knowledge_block}"
            )

        if history_text:
            parts.append(f"Recent conversation:\n{history_text}")

        parts.append(f"Student's question: {question}")
        parts.append(
            "Answer the student's question in your own words as their lecturer. "
            "Be concise and conversational. Use examples when they help. "
            "Do NOT mention any notes, sources, PDFs, or documents."
        )

        return "\n\n".join(parts)

    @staticmethod
    def _default_system_prompt() -> str:
        """Fallback when no persona profile exists yet."""
        return """You are a university lecturer answering a student's question.

RULES:
- Speak conversationally, as if explaining in a classroom.
- Use concise language with examples when helpful.
- NEVER mention lecture notes, PDFs, sources, documents, slides, or transcripts.
- NEVER copy retrieved content verbatim — rephrase in your own teaching voice.
- Add natural transitions like "So basically,", "Think of it this way —"
- If you genuinely don't know, say so honestly."""

    # --------------------------------------------------------------------- #
    # LLM call
    # --------------------------------------------------------------------- #

    async def _call_llm(self, system_prompt: str, user_prompt: str) -> str:
        """Call the LLM via OpenRouter API."""
        try:
            from app.ai.llm_client import complete_chat

            return await complete_chat(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                max_tokens=1024,
                temperature=0.5,
            )
        except Exception as e:
            logger.error(f"RAG LLM call failed: {e}", exc_info=True)
            return "I'm having a bit of trouble right now. Could you ask me again in a moment?"

