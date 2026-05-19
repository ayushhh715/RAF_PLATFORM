from fastapi import APIRouter

from app.core.database import SessionLocal
from app.models.resume import Resume

from app.services.pdf_service import extract_text
from app.utils.chunker import chunk_text
from app.services.embedding_service import generate_embedding
from app.services.qdrant_service import store_embeddings


router = APIRouter(
    prefix="/resync",
    tags=["Resync"]
)


@router.post("/{resume_id}")
def resync_resume(resume_id: int):

    db = SessionLocal()

    resume = db.query(Resume).filter(
        Resume.id == resume_id
    ).first()

    if not resume:

        return {
            "error": "Resume not found"
        }

    try:

        resume.processing_status = "PROCESSING"

        db.commit()

        # Extract text again
        text = extract_text(resume.filepath)

        # Chunk text
        chunks = chunk_text(text)

        # Generate embeddings
        embeddings = []

        for chunk in chunks:

            vector = generate_embedding(chunk)

            embeddings.append(vector)

        # Store in Qdrant
        store_embeddings(
            chunks,
            embeddings,
            resume.id
        )

        # Success status
        resume.processing_status = "SUCCESS"

        db.commit()

        return {
            "message": "Resume re-synced successfully",
            "resume_id": resume.id,
            "status": resume.processing_status
        }

    except Exception as e:

        resume.processing_status = "FAILED"

        db.commit()

        return {
            "error": str(e)
        }