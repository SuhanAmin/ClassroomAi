"""
Lecture Processing Pipeline
============================
Processes uploaded lecture audio through the full pipeline:
  1. Transcribe audio (Whisper — CPU-bound, runs in thread pool)
  2. Generate notes via LLM (async HTTP)
  3. Generate PDF (CPU-bound)
  4. Generate embeddings and index (CPU-bound)
  5. Build/update lecturer persona (async HTTP, non-fatal)
  6. Extract voice sample for cloning (subprocess, non-fatal)

IMPORTANT: This module provides both sync and async entry points.
  - `process_lecture_audio_sync()` — for Celery workers
  - `process_lecture_audio_async()` — for FastAPI background tasks

When running inside the FastAPI process (no Celery), we use the async
version so that the event loop stays alive and the server doesn't freeze.
"""

import asyncio
import logging
import os
from datetime import datetime
from app.core.config import settings

logger = logging.getLogger(__name__)


# ─── Async entry point (for FastAPI BackgroundTasks) ────────────────────────

async def process_lecture_audio_async(lecture_id: str):
    """
    Async version of the processing pipeline. Runs CPU-bound work
    in a thread pool via asyncio.to_thread() to avoid blocking the
    FastAPI event loop.
    """
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.models.lecture import Lecture, Transcript, LectureStatus
    from app.models.note import Note

    sync_url = settings.DATABASE_URL.replace("+asyncpg", "")
    engine = create_engine(sync_url)

    try:
        with Session(engine) as db:
            lecture = db.query(Lecture).filter(Lecture.id == lecture_id).first()
            if not lecture or not lecture.audio_path:
                logger.error(f"Lecture or audio not found for {lecture_id}")
                return {"error": "Lecture or audio not found"}

            audio_path = os.path.abspath(lecture.audio_path)
            class_id = str(lecture.class_id)
            title = lecture.title

            # Delete any existing transcript/notes/vectors for a clean retry slate
            logger.info(f"[{lecture_id}] Cleaning up existing database records and vectors for retry...")
            db.query(Transcript).filter(Transcript.lecture_id == lecture_id).delete()
            db.query(Note).filter(Note.lecture_id == lecture_id).delete()
            db.commit()

            from app.ai.vector_store.factory import get_vector_store
            try:
                vs = get_vector_store()
                vs.delete_by_source(class_id, lecture_id)
            except Exception as vse:
                logger.warning(f"[{lecture_id}] Failed to delete vectors from store (non-fatal): {vse}")

            # ──────────────────────────────────────────────────────────
            # Step 1: Transcribe (CPU-bound → thread pool)
            # ──────────────────────────────────────────────────────────
            logger.info(f"[{lecture_id}] Step 1/6: Transcribing audio at {audio_path}")
            from app.ai.transcription import transcribe_audio

            result = await asyncio.to_thread(
                transcribe_audio, audio_path, settings.WHISPER_MODEL_SIZE
            )

            transcript = Transcript(
                lecture_id=lecture.id,
                content=result["text"],
                word_timestamps=result.get("segments"),
                language=result.get("language"),
            )
            db.add(transcript)
            db.commit()

            logger.info(f"[{lecture_id}] Transcription done ({len(result['text'])} chars)")

            # ──────────────────────────────────────────────────────────
            # Step 2: Generate notes via LLM (async HTTP)
            # ──────────────────────────────────────────────────────────
            logger.info(f"[{lecture_id}] Step 2/6: Generating notes via LLM")
            from app.ai.summarizer import generate_lecture_notes

            notes_data = await generate_lecture_notes(result["text"], title)

            # ──────────────────────────────────────────────────────────
            # Step 3: Generate PDF (CPU-bound → thread pool)
            # ──────────────────────────────────────────────────────────
            logger.info(f"[{lecture_id}] Step 3/6: Generating PDF")
            from app.ai.pdf_generator import generate_lecture_pdf

            pdf_dir = os.path.join(settings.STORAGE_BASE_PATH, "pdfs", class_id)
            os.makedirs(pdf_dir, exist_ok=True)
            pdf_path = os.path.join(pdf_dir, f"{lecture_id}.pdf")

            await asyncio.to_thread(
                generate_lecture_pdf,
                title=title,
                date=datetime.now().strftime("%B %d, %Y"),
                summary=notes_data.get("summary", ""),
                structured_notes=notes_data.get("structured_notes", []),
                key_concepts=notes_data.get("key_concepts", []),
                quiz_questions=notes_data.get("quiz_questions", []),
                output_path=pdf_path,
            )

            note = Note(
                lecture_id=lecture.id,
                summary=notes_data.get("summary", ""),
                structured_notes=notes_data.get("structured_notes", []),
                key_concepts=notes_data.get("key_concepts", []),
                quiz_questions=notes_data.get("quiz_questions", []),
                pdf_path=pdf_path,
            )
            db.add(note)

            # ──────────────────────────────────────────────────────────
            # Step 4: Generate embeddings and index (CPU-bound → thread)
            # ──────────────────────────────────────────────────────────
            logger.info(f"[{lecture_id}] Step 4/6: Generating embeddings")
            from app.ai.chunking import chunk_text
            from app.ai.embeddings import generate_embeddings
            from app.ai.vector_store.factory import get_vector_store

            chunks = chunk_text(result["text"])
            if chunks:
                chunk_texts = [c["text"] for c in chunks]
                embeddings = await asyncio.to_thread(generate_embeddings, chunk_texts)

                metadata = [{
                    "source_type": "lecture",
                    "source_id": str(lecture.id),
                    "chunk_index": c["index"],
                    "lecture_title": title,
                } for c in chunks]

                vs = get_vector_store()
                vs.add_documents(class_id, chunk_texts, embeddings, metadata)

            # ──────────────────────────────────────────────────────────
            # Step 5: Build lecturer persona (async HTTP, non-fatal)
            # ──────────────────────────────────────────────────────────
            logger.info(f"[{lecture_id}] Step 5/6: Building lecturer persona")
            try:
                all_transcripts = (
                    db.query(Transcript)
                    .join(Lecture, Lecture.id == Transcript.lecture_id)
                    .filter(Lecture.class_id == lecture.class_id)
                    .all()
                )
                transcript_texts = [t.content for t in all_transcripts if t.content]
                if transcript_texts:
                    from app.ai.persona_manager import build_persona_from_transcripts
                    await build_persona_from_transcripts(class_id, transcript_texts)
                    logger.info(f"[{lecture_id}] Persona built/updated for class {class_id}")
            except Exception as pe:
                logger.warning(f"[{lecture_id}] Persona build skipped (non-fatal): {pe}")

            # ──────────────────────────────────────────────────────────
            # Step 6: Extract voice sample (subprocess, non-fatal)
            # ──────────────────────────────────────────────────────────
            logger.info(f"[{lecture_id}] Step 6/6: Extracting voice sample")
            try:
                from app.ai.voice_service import auto_extract_voice_sample, get_voice_profile, save_voice_profile
                sample_path = auto_extract_voice_sample(class_id, audio_path)
                if sample_path:
                    db_voice = lecture.classroom.voice_profile if (lecture and lecture.classroom) else None
                    profile = get_voice_profile(class_id, db_voice_id=db_voice)
                    profile["has_clone_sample"] = True
                    profile["clone_sample_path"] = sample_path
                    save_voice_profile(class_id, profile)
                    logger.info(f"[{lecture_id}] Voice sample extracted at {sample_path}")
            except Exception as ve:
                logger.warning(f"[{lecture_id}] Voice sample extraction skipped (non-fatal): {ve}")

            # ──────────────────────────────────────────────────────────
            # Step 7: Mark completed
            # ──────────────────────────────────────────────────────────
            lecture.status = LectureStatus.COMPLETED
            db.commit()

            logger.info(f"[{lecture_id}] ✓ Processing completed successfully")
            return {"status": "completed", "lecture_id": lecture_id}

    except Exception as e:
        logger.error(f"Lecture processing FAILED for {lecture_id}: {e}", exc_info=True)
        try:
            with Session(engine) as db:
                lecture = db.query(Lecture).filter(Lecture.id == lecture_id).first()
                if lecture:
                    lecture.status = LectureStatus.FAILED
                    db.commit()
        except Exception:
            pass
        # Don't re-raise — this is a background task, raising crashes the server
        return {"status": "failed", "error": str(e)}


# ─── Sync entry point (for Celery workers) ──────────────────────────────────

def process_lecture_audio(lecture_id: str):
    """
    Sync wrapper for Celery. Creates its own event loop to run
    the async pipeline.
    """
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(process_lecture_audio_async(lecture_id))
    finally:
        loop.close()
