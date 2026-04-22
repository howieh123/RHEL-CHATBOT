from typing import List, Optional, Any
import logging
import qdrant_client
from llama_index.core import VectorStoreIndex, StorageContext, Document
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.core.indices.base import BaseIndex
from src.engine.feedback import get_corrections

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_index(
    documents: List[Document], 
    client: Optional[qdrant_client.QdrantClient] = None, 
    collection_name: str = "rhel_docs"
) -> BaseIndex:
    """
    Creates a RAG index using Qdrant as the vector store.
    
    Args:
        documents: A list of Document objects to index.
        client: An optional Qdrant client instance.
        collection_name: The name of the collection in Qdrant.
        
    Returns:
        VectorStoreIndex: The created index.
        
    Raises:
        ValueError: If documents are empty.
        Exception: If indexing fails due to connection or internal issues.
    """
    if not documents:
        raise ValueError("Documents list cannot be empty.")
        
    try:
        if client is None:
            logger.info("Initializing in-memory Qdrant client.")
            client = qdrant_client.QdrantClient(":memory:")
            
        vector_store = QdrantVectorStore(client=client, collection_name=collection_name)
        storage_context = StorageContext.from_defaults(vector_store=vector_store)
        
        logger.info(f"Creating index for collection '{collection_name}' with {len(documents)} docs.")
        return VectorStoreIndex.from_documents(documents, storage_context=storage_context)
    except Exception as e:
        logger.error(f"Failed to create index: {e}")
        raise

def query_engine(index: BaseIndex, query_text: str, client: Optional[qdrant_client.QdrantClient] = None) -> Any:
    """
    Queries the RAG engine, optionally injecting corrections from the golden layer.
    
    Args:
        index: The initialized VectorStoreIndex.
        query_text: The query to run against the RAG engine.
        client: Qdrant client for retrieving corrections.
        
    Returns:
        The response object from the query engine.
        
    Raises:
        ValueError: If query_text is empty.
        Exception: If querying fails.
    """
    if not query_text or not query_text.strip():
        raise ValueError("Query text cannot be empty.")
        
    try:
        # Retrieve corrections
        corrections = []
        if client:
            corrections = get_corrections(query_text, client)
        
        # Inject into query text if exists
        context_query = query_text
        if corrections:
            correction_text = "\n".join(corrections)
            context_query = f"{query_text}\n\nGolden Layer Corrections:\n{correction_text}"
            logger.info("Injected Golden Layer corrections into context.")
            
        engine = index.as_query_engine()
        return engine.query(context_query)
    except Exception as e:
        logger.error(f"Failed to query index: {e}")
        raise
