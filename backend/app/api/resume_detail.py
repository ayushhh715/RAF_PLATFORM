from fastapi import APIRouter

from app.core.database import SessionLocal
from app.models.resume import Resume


router = APIRouter(
    prefix="/resume",
    tags=["Resume Detail"]
)


@router.get("/{resume_id}")
def get_resume_detail(resume_id: int):

    db = SessionLocal()

    resume = db.query(Resume).filter(
        Resume.id == resume_id
    ).first()

    if not resume:

        return {
            "error": "Resume not found"
        }

    return {
        "id": resume.id,
        "filename": resume.filename,
        "filepath": resume.filepath,
        "upload_status": resume.upload_status,
        "processing_status": resume.processing_status
    } 