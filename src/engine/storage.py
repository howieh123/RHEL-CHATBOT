from typing import Optional
from qdrant_client import QdrantClient

def get_qdrant_client(location: str = ":memory:", path: Optional[str] = None) -> QdrantClient:
    """
    Returns an initialized QdrantClient instance.

    Args:
        location (str): The location of the Qdrant instance. Defaults to ":memory:".
        path (str, optional): Path to a directory for persistent storage.

    Returns:
        QdrantClient: An instance of the Qdrant client.

    Raises:
        RuntimeError: If the client cannot be initialized.
    """
    try:
        if path:
            return QdrantClient(path=path)
        return QdrantClient(location=location)
    except Exception as e:
        raise RuntimeError(f"Failed to connect to Qdrant: {e}")
