import pytest
from qdrant_client import QdrantClient
from llama_index.core import Settings
from llama_index.core.embeddings import MockEmbedding
from src.engine.feedback import store_correction, get_corrections

@pytest.fixture(autouse=True)
def setup_settings():
    Settings.embed_model = MockEmbedding(embed_dim=768)

@pytest.fixture
def qdrant_client():
    return QdrantClient(":memory:")

def test_store_and_retrieve_correction(qdrant_client):
    query = "How to install RHEL?"
    correction = "Use the Red Hat Subscription Manager."
    
    store_correction(query, correction, qdrant_client)
    corrections = get_corrections(query, qdrant_client)
    
    assert len(corrections) == 1
    assert corrections[0] == correction

def test_get_nonexistent_correction(qdrant_client):
    corrections = get_corrections("Some random query", qdrant_client)
    assert len(corrections) == 0
