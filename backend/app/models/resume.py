from sqlalchemy import Column, Integer, String

from app.core.database import Base


class Resume(Base):

    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)

    filename = Column(String, nullable=False)

    filepath = Column(String, nullable=False)

    upload_status = Column(String, default="UPLOADED")

    processing_status = Column(String, default="PENDING")