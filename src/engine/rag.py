from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.vector_stores.qdrant import QdrantVectorStore
import qdrant_client

def create_index(documents, client, collection_name):
    if client is None:
        client = qdrant_client.QdrantClient(":memory:")
    vector_store = QdrantVectorStore(client=client, collection_name=collection_name)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    return VectorStoreIndex.from_documents(documents, storage_context=storage_context)

def query_engine(index, query_text):
    return index.as_query_engine().query(query_text)
