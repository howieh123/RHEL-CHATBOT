import pytest
from src.engine.storage import get_qdrant_client

def test_qdrant_connection():
    client = get_qdrant_client(location=":memory:")
    assert client is not None
