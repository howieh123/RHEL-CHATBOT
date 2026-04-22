from qdrant_client import QdrantClient

def get_qdrant_client(location=":memory:"):
    """
    Returns a QdrantClient instance.
    Defaults to an in-memory instance for testing.
    """
    return QdrantClient(location=location)
