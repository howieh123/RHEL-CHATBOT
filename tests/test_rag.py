import os
import pytest
from llama_index.core import Document, Settings
from llama_index.core.embeddings import MockEmbedding
from src.engine.rag import create_index, query_engine

# Set testing environment variable for llama-index
os.environ["IS_TESTING"] = "true"
Settings.embed_model = MockEmbedding(embed_dim=8)

def test_rag_cycle():
    docs = [Document(text="RHEL is a Linux distribution."), Document(text="RHEL stands for Red Hat Enterprise Linux.")]
    index = create_index(docs, None, "test_collection")
    assert index is not None
    response = query_engine(index, "What is RHEL?")
    assert "RHEL" in str(response)

def test_create_index_empty_documents():
    with pytest.raises(ValueError, match="Documents list cannot be empty."):
        create_index([], None, "test_collection")

def test_query_engine_empty_text():
    docs = [Document(text="RHEL is a Linux distribution.")]
    index = create_index(docs, None, "test_collection")
    with pytest.raises(ValueError, match="Query text cannot be empty."):
        query_engine(index, "")

def test_create_index_failure_scenario(mocker):
    # Mock QdrantVectorStore to raise an exception
    mocker.patch('src.engine.rag.QdrantVectorStore', side_effect=Exception("Qdrant connection failed"))
    docs = [Document(text="RHEL is a Linux distribution.")]
    with pytest.raises(Exception, match="Qdrant connection failed"):
        create_index(docs, None, "test_collection")
