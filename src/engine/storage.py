from qdrant_client import QdrantClient

def get_qdrant_client(location: str = ":memory:") -> QdrantClient:
    """
    Returns an initialized QdrantClient instance.

    Args:
        location (str): The location of the Qdrant instance. Defaults to ":memory:".

    Returns:
        QdrantClient: An instance of the Qdrant client.

    Raises:
        RuntimeError: If the client cannot be initialized at the specified location.
    """
    try:
        return QdrantClient(location=location)
    except Exception as e:
        raise RuntimeError(f"Failed to connect to Qdrant at {location}: {e}")
