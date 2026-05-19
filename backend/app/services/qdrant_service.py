from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from qdrant_client.models import PointStruct

import uuid


client = QdrantClient(":memory:")

COLLECTION_NAME = "resumes"


def create_collection():

    collections = client.get_collections().collections

    collection_names = [c.name for c in collections]

    if COLLECTION_NAME not in collection_names:

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE
            )
        )


def store_embeddings(chunks, embeddings, resume_id):

    points = []

    for chunk, vector in zip(chunks, embeddings):

        point = PointStruct(
            id=str(uuid.uuid4()),
            vector=vector,
            payload={
                "resume_id": resume_id,
                "chunk": chunk
            }
        )

        points.append(point)

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )


def search_similar_chunks(query_embedding):

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        limit=5
    )

    return results.points