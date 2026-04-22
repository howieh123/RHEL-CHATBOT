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
