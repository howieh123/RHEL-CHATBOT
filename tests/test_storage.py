import pytest
from src.engine.storage import get_qdrant_client

def test_qdrant_connection():
    """Verify that we can connect to an in-memory Qdrant instance and list collections."""
    client = get_qdrant_client(location=":memory:")
    assert client is not None
    
    # Verify interaction with the client
    response = client.get_collections()
    assert response is not None
