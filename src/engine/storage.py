from typing import Optional
from qdrant_client import QdrantClient, AsyncQdrantClient

def get_qdrant_client(location: str = ":memory:", path: Optional[str] = None) -> QdrantClient:
    """Returns an initialized QdrantClient instance."""
    try:
        if path:
            return QdrantClient(path=path)
        return QdrantClient(location=location)
    except Exception as e:
        raise RuntimeError(f"Failed to connect to Qdrant: {e}")

def get_async_qdrant_client(location: str = ":memory:", path: Optional[str] = None) -> AsyncQdrantClient:
    """Returns an initialized AsyncQdrantClient instance."""
    try:
        if path:
            return AsyncQdrantClient(path=path)
        return AsyncQdrantClient(location=location)
    except Exception as e:
        raise RuntimeError(f"Failed to connect to Async Qdrant: {e}")
