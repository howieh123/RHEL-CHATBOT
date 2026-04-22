from qdrant_client import QdrantClient
from qdrant_client.http import models

CORRECTIONS_COLLECTION = "golden_layer_corrections"

def store_correction(query: str, correction: str, client: QdrantClient):
    """Stores user-provided correction for a query."""
    if not client.collection_exists(CORRECTIONS_COLLECTION):
        client.create_collection(
            collection_name=CORRECTIONS_COLLECTION,
            vectors_config=models.VectorParams(size=768, distance=models.Distance.COSINE),
        )
    
    # Store with payload. For simple retrieval, we can use a basic ID or hash the query.
    point_id = hash(query)
    client.upsert(
        collection_name=CORRECTIONS_COLLECTION,
        points=[
            models.PointStruct(
                id=point_id,
                vector=[0.0] * 768, # Placeholder vector
                payload={"query": query, "correction": correction}
            )
        ]
    )

def get_corrections(query: str, client: QdrantClient) -> list:
    """Retrieves saved corrections relevant to a query."""
    if not client.collection_exists(CORRECTIONS_COLLECTION):
        return []
    
    # Simple retrieval by matching query. Could be enhanced with vector search.
    results = client.scroll(
        collection_name=CORRECTIONS_COLLECTION,
        scroll_filter=models.Filter(
            must=[models.FieldCondition(key="query", match=models.MatchValue(value=query))]
        ),
        limit=5
    )
    return [r.payload["correction"] for r in results[0]]
