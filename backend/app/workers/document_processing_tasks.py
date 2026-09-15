import logging
from app.core.config import settings

logger = logging.getLogger(__name__)


def process_document(document_id: str):
    """Extract text from uploaded documents and add to vector index."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.models.document import Document, ProcessingStatus

    sync_url = settings.DATABASE_URL.replace("+asyncpg", "")
    engine = create_engine(sync_url)

    try:
        with Session(engine) as db:
            doc = db.query(Document).filter(Document.id == document_id).first()
            if not doc:
                logger.error(f"Document not found: {document_id}")
                return {"error": "Document not found"}

            doc.processing_status = ProcessingStatus.PROCESSING
            db.commit()

            import os
            file_path = os.path.abspath(doc.file_path)

            logger.info(f"[{document_id}] Processing document: {doc.original_filename} at {file_path}")

            # Extract text based on file type
            text = ""
            if doc.file_type == ".pdf":
                from PyPDF2 import PdfReader
                reader = PdfReader(file_path)
                for page in reader.pages:
                    text += page.extract_text() or ""
                    text += "\n\n"

            elif doc.file_type in [".docx", ".doc"]:
                from docx import Document as DocxDocument
                docx_doc = DocxDocument(file_path)
                for para in docx_doc.paragraphs:
                    text += para.text + "\n"

            elif doc.file_type in [".pptx", ".ppt"]:
                from pptx import Presentation
                prs = Presentation(file_path)
                for slide in prs.slides:
                    for shape in slide.shapes:
                        if hasattr(shape, "text"):
                            text += shape.text + "\n"
                    text += "\n\n"

            if not text.strip():
                doc.processing_status = ProcessingStatus.COMPLETED
                db.commit()
                logger.info(f"[{document_id}] No text extracted")
                return {"status": "completed", "message": "No text extracted"}

            # Chunk and embed
            logger.info(f"[{document_id}] Chunking and embedding text ({len(text)} chars)")
            from app.ai.chunking import chunk_text
            from app.ai.embeddings import generate_embeddings
            from app.ai.vector_store.factory import get_vector_store

            chunks = chunk_text(text)
            if chunks:
                chunk_texts = [c["text"] for c in chunks]
                embeddings = generate_embeddings(chunk_texts)

                metadata = [{
                    "source_type": "document",
                    "source_id": str(doc.id),
                    "chunk_index": c["index"],
                    "filename": doc.original_filename,
                } for c in chunks]

                vs = get_vector_store()
                vs.add_documents(str(doc.class_id), chunk_texts, embeddings, metadata)

            doc.processing_status = ProcessingStatus.COMPLETED
            db.commit()

            logger.info(f"[{document_id}] Processing completed, {len(chunks)} chunks embedded")
            return {"status": "completed", "document_id": document_id, "chunks": len(chunks)}

    except Exception as e:
        logger.error(f"Document processing failed for {document_id}: {e}", exc_info=True)
        try:
            with Session(engine) as db:
                doc = db.query(Document).filter(Document.id == document_id).first()
                if doc:
                    doc.processing_status = ProcessingStatus.FAILED
                    db.commit()
        except Exception as inner_e:
            logger.error(f"Failed to mark document {document_id} as FAILED: {inner_e}")
        raise e
