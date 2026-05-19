from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware

from app.api.uploads import router as upload_router

from app.core.database import Base, engine
from app.models.resume import Resume

from app.services.qdrant_service import create_collection
from app.api.search import router as search_router 
from app.api.resumes import router as resumes_router 
from app.api.resync import router as resync_router 
from app.api.resume_detail import router as resume_detail_router 

Base.metadata.create_all(bind=engine)

create_collection()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router)
app.include_router(search_router)
app.include_router(resumes_router) 
app.include_router(resync_router) 
app.include_router(resume_detail_router) 

@app.get("/")
def home():
    return {"message": "Backend Running"}  