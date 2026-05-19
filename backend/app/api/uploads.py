from fastapi import APIRouter, UploadFile, File
import shutil
import os

from app.core.database import SessionLocal
from app.models.resume import Resume

from app.services.pdf_service import extract_text
from app.utils.chunker import chunk_text
from app.services.embedding_service import generate_embedding
from app.services.qdrant_service import store_embeddings


router = APIRouter(
    prefix="/upload",
    tags=["Upload"]
)

UPLOAD_DIR = "app/uploads/resumes"


@router.post("/")
async def upload_file(file: UploadFile = File(...)):

    # Create file path
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    # Save PDF locally
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Create DB session
    db = SessionLocal()

    # Create resume metadata
    resume = Resume(
        filename=file.filename,
        filepath=file_path,
        upload_status="UPLOADED",
        processing_status="PENDING"
    )

    # Save metadata in SQLite
    db.add(resume)

    db.commit()

    db.refresh(resume)

    try:

        # Update processing status
        resume.processing_status = "PROCESSING"

        db.commit()

        # Extract text from PDF
        text = extract_text(file_path)

        # Chunk text
        chunks = chunk_text(text)

        # Generate embeddings
        embeddings = []

        for chunk in chunks:

            vector = generate_embedding(chunk)

            embeddings.append(vector)

        # Store embeddings in Qdrant
        store_embeddings(
            chunks,
            embeddings,
            resume.id
        )

        # Update success status
        resume.processing_status = "SUCCESS"

        db.commit()

        # Debug logs
        print("TOTAL EMBEDDINGS:", len(embeddings))

        print(embeddings[0])

        print(chunks)

        print(text)

    except Exception as e:

        # Update failed status
        resume.processing_status = "FAILED"

        db.commit()

        print("ERROR:", str(e))

    # API response
    return {
        "id": resume.id,
        "filename": resume.filename,
        "status": resume.processing_status
    }