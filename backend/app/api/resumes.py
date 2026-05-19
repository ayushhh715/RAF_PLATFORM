from fastapi import APIRouter

from app.core.database import SessionLocal
from app.models.resume import Resume


router = APIRouter(
    prefix="/resumes",
    tags=["Resumes"]
)


@router.get("/")
def get_resumes():

    db = SessionLocal()

    resumes = db.query(Resume).all()

    response = []

    for resume in resumes:

        response.append({
            "id": resume.id,
            "filename": resume.filename,
            "filepath": resume.filepath,
            "upload_status": resume.upload_status,
            "processing_status": resume.processing_status
        })

    return response 