import os
import uuid
import asyncio
import logging
from fastapi import APIRouter, Depends, Request, UploadFile, File
from fastapi.responses import StreamingResponse, FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from uuid import UUID

from app.core.database import get_db
from app.core.config import settings
from app.core.exceptions import NotFoundException, ForbiddenException, BadRequestException
from app.api.deps import get_current_user, verify_class_access
from app.models.user import User
from app.models.chat import MessageRole
from app.repositories.chat_repo import ChatSessionRepository, ChatMessageRepository
from app.repositories.class_repo import ClassRepository
from app.schemas.chat import (
    ChatSessionCreate, ChatSessionResponse, ChatMessageCreate,
    ChatMessageResponse, ChatHistoryResponse, VoiceMessageResponse,
)
from app.storage.factory import get_storage_service

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Chat"])


@router.post("/classes/{class_id}/chat", response_model=ChatSessionResponse)
async def create_chat_session(
    class_id: UUID,
    data: ChatSessionCreate,
    current_user: User = Depends(verify_class_access),
    db: AsyncSession = Depends(get_db),
):
    """Create a new chat session for a class."""
    repo = ChatSessionRepository(db)
    session = await repo.create(
        class_id=class_id,
        user_id=current_user.id,
        title=data.title or "New Chat",
    )
    return ChatSessionResponse(
        **{c.name: getattr(session, c.name) for c in session.__table__.columns},
        message_count=0,
    )


@router.get("/classes/{class_id}/chat/sessions", response_model=List[ChatSessionResponse])
async def list_chat_sessions(
    class_id: UUID,
    current_user: User = Depends(verify_class_access),
    db: AsyncSession = Depends(get_db),
):
    """List user's chat sessions for a class."""
    repo = ChatSessionRepository(db)
    sessions = await repo.get_by_class_and_user(class_id, current_user.id)

    msg_repo = ChatMessageRepository(db)
    results = []
    for s in sessions:
        count = await msg_repo.count_by_session(s.id)
        results.append(ChatSessionResponse(
            **{c.name: getattr(s, c.name) for c in s.__table__.columns},
            message_count=count,
        ))
    return results


@router.post("/chat/{session_id}/message", response_model=ChatMessageResponse)
async def send_message(
    session_id: UUID,
    data: ChatMessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Send a message and get an AI response from the RAG engine."""
    session_repo = ChatSessionRepository(db)
    session = await session_repo.get_by_id(session_id)
    if not session or session.user_id != current_user.id:
        raise NotFoundException("Chat session not found")

    # Save user message
    msg_repo = ChatMessageRepository(db)
    await msg_repo.create(
        session_id=session_id,
        role=MessageRole.USER,
        content=data.content,
    )

    # Get conversation history for context
    history = await msg_repo.get_by_session(session_id, limit=10)

    # Generate AI response via RAG
    try:
        from app.ai.rag_engine import RAGEngine
        rag = RAGEngine()
        response = await rag.query(
            class_id=session.class_id,
            question=data.content,
            chat_history=[(m.role.value, m.content) for m in history[:-1]],  # Exclude current
        )
        ai_content = response["answer"]
        citations = response.get("citations", [])
    except Exception as e:
        ai_content = f"I apologize, but I'm having trouble processing your question right now. Please try again later. (Error: {str(e)[:100]})"
        citations = None

    # Save AI response
    ai_message = await msg_repo.create(
        session_id=session_id,
        role=MessageRole.ASSISTANT,
        content=ai_content,
        citations=citations,
    )

    response_data = ChatMessageResponse.model_validate(ai_message)
    response_data.audio_url = f"/api/chat/messages/{ai_message.id}/audio"

    # Pre-synthesize audio response in the background
    try:
        audio_dir = os.path.join(settings.STORAGE_BASE_PATH, "audio", "tts")
        os.makedirs(audio_dir, exist_ok=True)
        audio_path = os.path.join(audio_dir, f"{ai_message.id}.mp3")

        class_repo = ClassRepository(db)
        classroom = await class_repo.get_by_id(session.class_id)
        from app.ai.voice_service import synthesize_text_to_voice, DEFAULT_LECTURER_VOICE
        voice_profile = classroom.voice_profile if classroom else DEFAULT_LECTURER_VOICE

        await synthesize_text_to_voice(ai_content, voice_profile, audio_path, class_id=str(session.class_id))
        # Remove 0-byte files from failed synthesis so the /audio endpoint retries
        if os.path.exists(audio_path) and os.path.getsize(audio_path) == 0:
            os.remove(audio_path)
    except Exception as e:
        logger.error(f"Failed to pre-synthesize audio: {e}")
        if os.path.exists(audio_path) and os.path.getsize(audio_path) == 0:
            os.remove(audio_path)

    return response_data


@router.post("/chat/{session_id}/message/voice", response_model=VoiceMessageResponse)
async def send_voice_message(
    session_id: UUID,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Send a voice message (audio clip), transcribe it, run RAG, and get text/audio AI response."""
    session_repo = ChatSessionRepository(db)
    session = await session_repo.get_by_id(session_id)
    if not session or session.user_id != current_user.id:
        raise NotFoundException("Chat session not found")

    # 1. Save uploaded voice command file temporarily
    storage = get_storage_service()
    temp_filename = f"temp_voice_{uuid.uuid4()}.webm"
    
    temp_path = await storage.save_file(
        file=file,
        directory="audio/temp",
        filename=temp_filename,
    )
    abs_temp_path = os.path.abspath(temp_path)

    # 2. Transcribe voice command to text query using Whisper
    try:
        from app.ai.transcription import transcribe_audio
        transcription_result = await asyncio.to_thread(
            transcribe_audio, abs_temp_path, settings.WHISPER_MODEL_SIZE
        )
        user_query = transcription_result.get("text", "")
    except Exception as e:
        if os.path.exists(abs_temp_path):
            os.remove(abs_temp_path)
        raise BadRequestException(f"Failed to transcribe voice command: {str(e)}")

    # Clean up temp file
    if os.path.exists(abs_temp_path):
        os.remove(abs_temp_path)

    if not user_query or not user_query.strip():
        raise BadRequestException("Could not understand voice command. Please speak clearly.")

    # 3. Save user's transcribed message
    msg_repo = ChatMessageRepository(db)
    user_message = await msg_repo.create(
        session_id=session_id,
        role=MessageRole.USER,
        content=user_query,
    )

    # 4. Get conversation history for RAG context
    history = await msg_repo.get_by_session(session_id, limit=10)

    # 5. Generate AI response via RAG
    try:
        from app.ai.rag_engine import RAGEngine
        rag = RAGEngine()
        response = await rag.query(
            class_id=session.class_id,
            question=user_query,
            chat_history=[(m.role.value, m.content) for m in history[:-1]],
        )
        ai_content = response["answer"]
        citations = response.get("citations", [])
    except Exception as e:
        ai_content = f"I apologize, but I'm having trouble processing your question right now. Please try again later. (Error: {str(e)[:100]})"
        citations = None

    # 6. Save AI response
    ai_message = await msg_repo.create(
        session_id=session_id,
        role=MessageRole.ASSISTANT,
        content=ai_content,
        citations=citations,
    )

    user_response_data = ChatMessageResponse.model_validate(user_message)

    assistant_response_data = ChatMessageResponse.model_validate(ai_message)
    assistant_response_data.audio_url = f"/api/chat/messages/{ai_message.id}/audio"

    # 7. Pre-synthesize audio response
    try:
        audio_dir = os.path.join(settings.STORAGE_BASE_PATH, "audio", "tts")
        os.makedirs(audio_dir, exist_ok=True)
        audio_path = os.path.join(audio_dir, f"{ai_message.id}.mp3")

        class_repo = ClassRepository(db)
        classroom = await class_repo.get_by_id(session.class_id)
        from app.ai.voice_service import synthesize_text_to_voice, DEFAULT_LECTURER_VOICE
        voice_profile = classroom.voice_profile if classroom else DEFAULT_LECTURER_VOICE

        await synthesize_text_to_voice(ai_content, voice_profile, audio_path, class_id=str(session.class_id))
        if os.path.exists(audio_path) and os.path.getsize(audio_path) == 0:
            os.remove(audio_path)
    except Exception as e:
        logger.error(f"Failed to pre-synthesize audio: {e}")
        if os.path.exists(audio_path) and os.path.getsize(audio_path) == 0:
            os.remove(audio_path)

    return VoiceMessageResponse(
        user_message=user_response_data,
        assistant_message=assistant_response_data
    )


@router.get("/chat/messages/{message_id}/audio")
async def get_message_audio(
    message_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Stream the synthesized audio response for a message."""
    # 1. Retrieve the message
    msg_repo = ChatMessageRepository(db)
    msg = await msg_repo.get_by_id(message_id)
    if not msg or msg.role != MessageRole.ASSISTANT:
        raise NotFoundException("Message audio not found")

    # 2. Define path
    audio_dir = os.path.join(settings.STORAGE_BASE_PATH, "audio", "tts")
    os.makedirs(audio_dir, exist_ok=True)
    audio_path = os.path.join(audio_dir, f"{message_id}.mp3")

    # 3. If audio doesn't exist (or is empty from a prior failed synthesis), synthesize it
    if os.path.exists(audio_path) and os.path.getsize(audio_path) == 0:
        os.remove(audio_path)  # Remove empty leftover so we retry synthesis

    if not os.path.exists(audio_path):
        # Get class voice profile
        session_repo = ChatSessionRepository(db)
        session = await session_repo.get_by_id(msg.session_id)
        if not session:
            raise NotFoundException("Session not found")

        class_repo = ClassRepository(db)
        classroom = await class_repo.get_by_id(session.class_id)
        from app.ai.voice_service import synthesize_text_to_voice, DEFAULT_LECTURER_VOICE
        voice_profile = classroom.voice_profile if classroom else DEFAULT_LECTURER_VOICE

        # Generate the speech
        success = await synthesize_text_to_voice(msg.content, voice_profile, audio_path, class_id=str(session.class_id))
        if not success:
            raise NotFoundException("Failed to generate voice response")

    return FileResponse(
        path=audio_path,
        media_type="audio/mpeg",
        filename=f"{message_id}.mp3"
    )


@router.get("/chat/{session_id}/history", response_model=ChatHistoryResponse)
async def get_chat_history(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get full chat history for a session."""
    session_repo = ChatSessionRepository(db)
    session = await session_repo.get_by_id(session_id)
    if not session or session.user_id != current_user.id:
        raise NotFoundException("Chat session not found")

    msg_repo = ChatMessageRepository(db)
    messages = await msg_repo.get_by_session(session_id)

    formatted_messages = []
    for m in messages:
        msg_resp = ChatMessageResponse.model_validate(m)
        if m.role == MessageRole.ASSISTANT:
            msg_resp.audio_url = f"/api/chat/messages/{m.id}/audio"
        formatted_messages.append(msg_resp)

    return ChatHistoryResponse(
        session=ChatSessionResponse(
            **{c.name: getattr(session, c.name) for c in session.__table__.columns},
            message_count=len(messages),
        ),
        messages=formatted_messages,
    )


# ─── Voice Profile & Persona Management ────────────────────────────────────


@router.get("/classes/{class_id}/voice-profile")
async def get_class_voice_profile(
    class_id: UUID,
    current_user: User = Depends(verify_class_access),
    db: AsyncSession = Depends(get_db),
):
    """Get the current voice profile for a class."""
    class_repo = ClassRepository(db)
    classroom = await class_repo.get_by_id(class_id)
    db_voice = classroom.voice_profile if classroom else None

    from app.ai.voice_service import get_voice_profile, MALE_VOICES, FEMALE_VOICES
    profile = get_voice_profile(str(class_id), db_voice_id=db_voice)
    return {
        "profile": profile,
        "available_male_voices": list(MALE_VOICES.keys()),
        "available_female_voices": list(FEMALE_VOICES.keys()),
    }


@router.post("/classes/{class_id}/voice-clone")
async def upload_voice_clone(
    class_id: UUID,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Upload a lecturer voice sample for voice cloning."""
    # Verify lecturer ownership
    class_repo = ClassRepository(db)
    classroom = await class_repo.get_by_id(class_id)
    if not classroom or classroom.lecturer_id != current_user.id:
        raise ForbiddenException("Only the class lecturer can upload voice samples")

    # Save the voice sample
    content = await file.read()
    if len(content) < 1000:
        raise BadRequestException("Audio file is too small. Please upload a clear voice sample (at least 10 seconds).")

    from app.ai.voice_service import (
        save_voice_clone_sample,
        get_voice_profile,
        save_voice_profile,
        delete_fish_audio_voice_model,
        create_fish_audio_voice_model
    )
    filename = f"clone_sample_{uuid.uuid4()}{os.path.splitext(file.filename or '.wav')[1]}"
    sample_path = save_voice_clone_sample(str(class_id), content, filename)

    # Update voice profile, removing old model if exists
    profile = get_voice_profile(str(class_id), db_voice_id=classroom.voice_profile if classroom else None)
    old_model_id = profile.get("fish_audio_model_id")
    if old_model_id:
        try:
            await delete_fish_audio_voice_model(old_model_id)
        except Exception as e:
            logger.warning(f"Failed to delete old Fish Audio model {old_model_id}: {e}")

    # Eagerly create the new voice model with Fish Audio
    new_model_id = None
    try:
        new_model_id = await create_fish_audio_voice_model(
            class_id=str(class_id),
            reference_audio_path=sample_path,
            title=f"Lecturer Voice — Class {str(class_id)[:8]}",
        )
    except Exception as e:
        logger.error(f"Failed to eagerly create voice model on Fish Audio: {e}")

    profile["fish_audio_model_id"] = new_model_id
    profile["has_clone_sample"] = True
    profile["clone_sample_path"] = sample_path
    profile["voice_cloning_enabled"] = True
    save_voice_profile(str(class_id), profile)

    from app.ai.voice_service import get_voice_clone_status
    return {
        "message": "Voice sample uploaded successfully. The AI assistant will now speak in the lecturer's cloned voice.",
        "clone_status": get_voice_clone_status(str(class_id), db_voice_id=classroom.voice_profile if classroom else None),
    }


@router.delete("/classes/{class_id}/voice-clone")
async def remove_voice_clone(
    class_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove the voice clone sample for a class."""
    class_repo = ClassRepository(db)
    classroom = await class_repo.get_by_id(class_id)
    if not classroom or classroom.lecturer_id != current_user.id:
        raise ForbiddenException("Only the class lecturer can manage voice samples")

    from app.ai.voice_service import (
        delete_voice_clone_sample,
        get_voice_profile,
        save_voice_profile,
        get_voice_clone_status,
        delete_fish_audio_voice_model
    )
    delete_voice_clone_sample(str(class_id))

    # Update profile
    profile = get_voice_profile(str(class_id), db_voice_id=classroom.voice_profile if classroom else None)
    
    # Delete model from Fish Audio
    old_model_id = profile.get("fish_audio_model_id")
    if old_model_id:
        try:
            await delete_fish_audio_voice_model(old_model_id)
        except Exception as e:
            logger.warning(f"Failed to delete Fish Audio model {old_model_id} on sample removal: {e}")

    profile["fish_audio_model_id"] = None
    profile["has_clone_sample"] = False
    profile.pop("clone_sample_path", None)
    save_voice_profile(str(class_id), profile)

    return {
        "message": "Voice clone sample removed. AI assistant will use Edge TTS voice.",
        "clone_status": get_voice_clone_status(str(class_id), db_voice_id=classroom.voice_profile if classroom else None),
    }


@router.get("/classes/{class_id}/voice-clone/status")
async def get_clone_status(
    class_id: UUID,
    current_user: User = Depends(verify_class_access),
    db: AsyncSession = Depends(get_db),
):
    """Get the current voice cloning status for a class."""
    class_repo = ClassRepository(db)
    classroom = await class_repo.get_by_id(class_id)
    db_voice = classroom.voice_profile if classroom else None

    from app.ai.voice_service import get_voice_clone_status
    return get_voice_clone_status(str(class_id), db_voice_id=db_voice)


@router.post("/classes/{class_id}/voice-clone/toggle")
async def toggle_voice_cloning(
    class_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Toggle voice cloning on/off for a class."""
    class_repo = ClassRepository(db)
    classroom = await class_repo.get_by_id(class_id)
    if not classroom or classroom.lecturer_id != current_user.id:
        raise ForbiddenException("Only the class lecturer can toggle voice cloning")

    from app.ai.voice_service import get_voice_profile, save_voice_profile, get_voice_clone_status
    profile = get_voice_profile(str(class_id), db_voice_id=classroom.voice_profile if classroom else None)
    current = profile.get("voice_cloning_enabled", True)
    profile["voice_cloning_enabled"] = not current
    save_voice_profile(str(class_id), profile)

    status = get_voice_clone_status(str(class_id), db_voice_id=classroom.voice_profile if classroom else None)
    return {
        "message": f"Voice cloning {'enabled' if not current else 'disabled'}",
        "clone_status": status,
    }


@router.post("/classes/{class_id}/rebuild-persona")
async def rebuild_persona(
    class_id: UUID,
    current_user: User = Depends(verify_class_access),
    db: AsyncSession = Depends(get_db),
):
    """Manually rebuild the lecturer persona from all class transcripts."""
    from app.models.lecture import Lecture, Transcript
    from sqlalchemy import select

    # Fetch all transcripts for the class
    result = await db.execute(
        select(Transcript)
        .join(Lecture, Lecture.id == Transcript.lecture_id)
        .where(Lecture.class_id == class_id)
    )
    transcripts = result.scalars().all()

    if not transcripts:
        raise BadRequestException("No transcripts available. Upload and process a lecture first.")

    transcript_texts = [t.content for t in transcripts if t.content]

    from app.ai.persona_manager import build_persona_from_transcripts
    persona = await build_persona_from_transcripts(
        str(class_id),
        transcript_texts,
        force_rebuild=True,
    )

    return {
        "message": "Persona rebuilt successfully",
        "persona": persona,
    }

