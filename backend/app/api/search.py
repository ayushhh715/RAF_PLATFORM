from fastapi import APIRouter

from app.services.embedding_service import generate_embedding
from app.services.qdrant_service import search_similar_chunks


router = APIRouter(
    prefix="/search",
    tags=["Search"]
)


@router.get("/")
async def search(query: str):

    query_vector = generate_embedding(query)

    results = search_similar_chunks(query_vector)

    response = []

    for result in results:

        response.append({
            "score": result.score,
            "chunk": result.payload["chunk"],
            "resume_id": result.payload["resume_id"]
        })

    return response