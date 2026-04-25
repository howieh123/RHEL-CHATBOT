import hashlib
import uuid
import os
from typing import List, Optional
from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models
from llama_index.core import Settings

CORRECTIONS_COLLECTION = os.getenv("QDRANT_CORRECTIONS_COLLECTION", "golden_layer_corrections")

def _generate_embedding(text: str) -> List[float]:
    """Generates a real embedding using the configured embedding model."""
    # Settings.embed_model is now a GoogleGenAIEmbedding instance
    return Settings.embed_model.get_text_embedding(text)

def _generate_point_id(query: str) -> str:
    """Generates a deterministic UUID for a query string."""
    # Convert SHA256 hex to a valid UUID format
    hash_hex = hashlib.sha256(query.encode("utf-8")).hexdigest()
    return str(uuid.UUID(hash_hex[:32]))

async def store_correction(query: str, correction: str, client: AsyncQdrantClient) -> None:
    """
    Stores user-provided correction for a query, indexed by embedding.

    Args:
        query: The user query that needed a correction.
        correction: The correct information to store.
        client: The AsyncQdrant client instance.
    """
    # Generate embedding first to know the dimension
    embedding = _generate_embedding(query)
    vector_size = len(embedding)

    if not await client.collection_exists(CORRECTIONS_COLLECTION):
        await client.create_collection(
            collection_name=CORRECTIONS_COLLECTION,
            vectors_config=models.VectorParams(size=vector_size, distance=models.Distance.COSINE),
        )

    # Store with payload.
    point_id = _generate_point_id(query)
    await client.upsert(
        collection_name=CORRECTIONS_COLLECTION,
        points=[
            models.PointStruct(
                id=point_id,
                vector=embedding,
                payload={"query": query, "correction": correction}
            )
        ]
    )

async def get_corrections(query: str, client: AsyncQdrantClient, top_k: int = 5) -> List[str]:
    """
    Retrieves saved corrections semantically relevant to a query.

    Args:
        query: The user query to find corrections for.
        client: The AsyncQdrant client instance.
        top_k: Number of corrections to retrieve.

    Returns:
        List of strings containing the retrieved corrections.
    """
    if not await client.collection_exists(CORRECTIONS_COLLECTION):
        return []
    
    # Generate embedding for the query
    embedding = _generate_embedding(query)
    
    # Semantic search using query_points
    results = await client.query_points(
        collection_name=CORRECTIONS_COLLECTION,
        query=embedding,
        limit=top_k
    )
    
    return [r.payload["correction"] for r in results.points]
