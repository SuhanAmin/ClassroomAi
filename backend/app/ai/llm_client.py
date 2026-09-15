"""
Robust LLM client wrapper for OpenRouter API.
Provides:
- Automatic retries with exponential backoff for 429 (Rate Limit) and 5xx errors.
- Automatic fallback to alternative free models (like openrouter/free) if the configured model is unavailable.
- Safe response parsing to avoid NoneType/KeyError crashes.
"""

import asyncio
import logging
import httpx
from typing import List, Dict, Any, Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

# List of backup free models to try if the main one fails/rate-limits
BACKUP_MODES = [
    "openrouter/free",
    "meta-llama/llama-3.1-8b-instruct:free",
    "google/gemma-2-9b-it:free",
    "qwen/qwen-2.5-72b-instruct:free",
]


async def complete_chat(
    messages: List[Dict[str, str]],
    temperature: float = 0.2,
    max_tokens: int = 1024,
    preferred_model: Optional[str] = None,
    retries: int = 3,
    backoff_factor: float = 2.0,
) -> str:
    """
    Send a completion request to OpenRouter with robust error handling,
    retries, and fallback models.
    """
    model_to_use = preferred_model or settings.LLM_MODEL
    models_to_try = [model_to_use]
    
    # Add backup models if they aren't already the main model
    for backup in BACKUP_MODES:
        if backup not in models_to_try:
            models_to_try.append(backup)

    last_error = ""
    
    for model in models_to_try:
        current_delay = 1.0
        for attempt in range(retries):
            try:
                logger.info(f"LLM request to {model} (attempt {attempt + 1}/{retries})")
                
                async with httpx.AsyncClient(timeout=120.0) as client:
                    response = await client.post(
                        f"{settings.LLM_BASE_URL}/chat/completions",
                        headers={
                            "Authorization": f"Bearer {settings.LLM_API_KEY}",
                            "Content-Type": "application/json",
                        },
                        json={
                            "model": model,
                            "messages": messages,
                            "max_tokens": max_tokens,
                            "temperature": temperature,
                        },
                    )

                    # Handle successful response
                    if response.status_code == 200:
                        resp_data = response.json()
                        choices = resp_data.get("choices", [])
                        if not choices:
                            raise ValueError(f"OpenRouter returned empty choices: {resp_data}")
                        
                        message = choices[0].get("message")
                        if not message:
                            raise ValueError(f"OpenRouter message object is missing: {resp_data}")
                            
                        content = message.get("content")
                        if content is None:
                            raise ValueError(f"OpenRouter returned null content: {resp_data}")
                            
                        return content
                    
                    # Handle rate limit (429) or server errors (5xx)
                    if response.status_code in (429, 500, 502, 503, 504):
                        err_msg = f"HTTP {response.status_code}: {response.text[:200]}"
                        logger.warning(f"Temporary LLM error for model {model}: {err_msg}. Retrying in {current_delay}s...")
                        last_error = err_msg
                        await asyncio.sleep(current_delay)
                        current_delay *= backoff_factor
                        continue
                    else:
                        # Non-retryable error (e.g. 400 Bad Request, 401 Unauthorized)
                        raise ValueError(f"HTTP {response.status_code}: {response.text[:200]}")

            except (httpx.HTTPError, ValueError, KeyError) as e:
                logger.warning(f"LLM call error for model {model} (attempt {attempt + 1}): {e}")
                last_error = str(e)
                if attempt < retries - 1:
                    await asyncio.sleep(current_delay)
                    current_delay *= backoff_factor
                else:
                    break

        logger.warning(f"Model {model} failed all attempts or returned permanent error. Trying next model...")

    raise RuntimeError(f"All LLM models and fallbacks failed. Last error: {last_error}")
