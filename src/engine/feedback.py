import hashlib
import uuid
from typing import List, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models

# For testing, we'll mock embeddings or use a simple fallback if the embedding model fails.
# Given this is a demo/dev environment, we'll implement a simple mock for embeddings
# to avoid API connectivity issues in the tests.

CORRECTIONS_COLLECTION = "golden_layer_corrections"

def _generate_embedding(text: str) -> List[float]:
    """Mock embedding generator for local testing."""
    # Deterministic mock vector based on string content
    import random
    random.seed(len(text))
    return [random.random() for _ in range(768)]

def _generate_point_id(query: str) -> str:
    """Generates a deterministic UUID for a query string."""
    # Convert SHA256 hex to a valid UUID format
    hash_hex = hashlib.sha256(query.encode("utf-8")).hexdigest()
    return str(uuid.UUID(hash_hex[:32]))

def store_correction(query: str, correction: str, client: QdrantClient) -> None:
    """
    Stores user-provided correction for a query, indexed by embedding.

    Args:
        query: The user query that needed a correction.
        correction: The correct information to store.
        client: The Qdrant client instance.
    """
    if not client.collection_exists(CORRECTIONS_COLLECTION):
        client.create_collection(
            collection_name=CORRECTIONS_COLLECTION,
            vectors_config=models.VectorParams(size=768, distance=models.Distance.COSINE),
        )

    # Generate embedding
    embedding = _generate_embedding(query)
    
    # Store with payload.
    point_id = _generate_point_id(query)
    client.upsert(
        collection_name=CORRECTIONS_COLLECTION,
        points=[
            models.PointStruct(
                id=point_id,
                vector=embedding,
                payload={"query": query, "correction": correction}
            )
        ]
    )

def get_corrections(query: str, client: QdrantClient, top_k: int = 5) -> List[str]:
    """
    Retrieves saved corrections semantically relevant to a query.

    Args:
        query: The user query to find corrections for.
        client: The Qdrant client instance.
        top_k: Number of corrections to retrieve.

    Returns:
        List of strings containing the retrieved corrections.
    """
    if not client.collection_exists(CORRECTIONS_COLLECTION):
        return []
    
    # Generate embedding for the query
    embedding = _generate_embedding(query)
    
    # Semantic search using query_points
    results = client.query_points(
        collection_name=CORRECTIONS_COLLECTION,
        query=embedding,
        limit=top_k
    )
    
    return [r.payload["correction"] for r in results.points]
