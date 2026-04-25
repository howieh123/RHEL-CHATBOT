import time
import asyncio
from typing import List, Optional, Any
import logging
import qdrant_client
from ddgs import DDGS
from llama_index.core import VectorStoreIndex, StorageContext, Document, Settings, PromptTemplate
from llama_index.core.embeddings import BaseEmbedding
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.core.indices.base import BaseIndex
from src.engine.feedback import get_corrections

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ThrottledEmbedding(BaseEmbedding):
    """Wrapper that enforces a strict delay between embedding requests."""
    def __init__(self, inner: BaseEmbedding, delay: float = 7.0):
        super().__init__(
            model_name=inner.model_name,
            embed_batch_size=1,
            callback_manager=inner.callback_manager
        )
        self._inner = inner
        self._delay = delay

    def _get_query_embedding(self, query: str) -> List[float]:
        time.sleep(self._delay)
        return self._inner._get_query_embedding(query)

    def _get_text_embedding(self, text: Any) -> List[float]:
        # Handle cases where LlamaIndex passes a Document or Node instead of a string
        content = text.get_content() if hasattr(text, "get_content") else str(text)
        print(f"Embedding chunk (throttled {self._delay}s)...")
        time.sleep(self._delay)
        return self._inner._get_text_embedding(content)

    def _get_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        # Enforce sequential embedding even if batch is requested
        results = []
        for text in texts:
            results.append(self._get_text_embedding(text))
        return results

    async def _aget_query_embedding(self, query: str) -> List[float]:
        await asyncio.sleep(self._delay)
        return await self._inner._aget_query_embedding(query)

    async def _aget_text_embedding(self, text: str) -> List[float]:
        await asyncio.sleep(self._delay)
        return await self._inner._aget_text_embedding(text)

async def create_index(
    documents: List[Document], 
    aclient: Optional[qdrant_client.AsyncQdrantClient] = None, 
    collection_name: str = "rhel_docs"
) -> BaseIndex:
    """Creates a RAG index by manually inserting documents to avoid SDK validation errors."""
    if not documents:
        raise ValueError("Documents list cannot be empty.")
        
    try:
        if aclient is None:
            aclient = qdrant_client.AsyncQdrantClient(":memory:")
            
        vector_store = QdrantVectorStore(aclient=aclient, collection_name=collection_name)
        
        # Apply strict throttling to the global settings
        if not isinstance(Settings.embed_model, ThrottledEmbedding):
            Settings.embed_model = ThrottledEmbedding(Settings.embed_model)
        
        # Determine vector size
        sample_embedding = Settings.embed_model.get_text_embedding("sample")
        vector_size = len(sample_embedding)
        
        if not await aclient.collection_exists(collection_name):
            await aclient.create_collection(
                collection_name=collection_name,
                vectors_config=qdrant_client.http.models.VectorParams(
                    size=vector_size, 
                    distance=qdrant_client.http.models.Distance.COSINE
                ),
            )
            
        storage_context = StorageContext.from_defaults(vector_store=vector_store)
        
        # Create an empty index first
        index = VectorStoreIndex.from_documents([], storage_context=storage_context)
        
        print(f"[bold blue]Indexing {len(documents)} source documents...[/bold blue]")
        for i, doc in enumerate(documents):
            # Manually insert to ensure we only pass text/metadata, bypassing internal SDK issues
            print(f" - Processing source {i+1}/{len(documents)}: {doc.metadata.get('source', 'unknown')}")
            await index.ainsert(doc)
            
        return index
    except Exception as e:
        logger.error(f"Failed to create index: {e}")
        raise

async def query_engine(
    index: BaseIndex, 
    query_text: str, 
    aclient: Optional[qdrant_client.AsyncQdrantClient] = None,
    allow_web_search: bool = True
) -> Any:
    """Queries the RAG engine, with automatic web-search fallback."""
    if not query_text or not query_text.strip():
        raise ValueError("Query text cannot be empty.")
        
    try:
        # 1. Standard Retrieval + Corrections
        corrections = []
        if aclient:
            corrections = await get_corrections(query_text, aclient)
        
        context_query = query_text
        if corrections:
            correction_text = "\n".join(corrections)
            context_query = f"{query_text}\n\nGolden Layer Corrections:\n{correction_text}"
            
        # Configure the engine to be more thorough (retrieve top 5 nodes)
        engine = index.as_query_engine(similarity_top_k=5)

        # Define the template using PromptTemplate class
        qa_template = PromptTemplate(
            "You are a Senior Linux Systems Architect. Your goal is to provide precise answers.\n"
            "STRICT RULE: Only answer using the provided context (official docs or user corrections).\n"
            "If the answer is NOT in the context, you MUST say: 'I do not have enough information in my knowledge base.'\n"
            "Do NOT use your general knowledge to fill in gaps.\n"
            "ALWAYS provide exact terminal commands in Markdown code blocks.\n"
            "Context information is below.\n"
            "---------------------\n"
            "{context_str}\n"
            "---------------------\n"
            "Query: {query_str}\n"
        )

        engine.update_prompts({
            "response_synthesizer:text_qa_template": qa_template
        })
        
        # Use await for the async query
        response = await engine.aquery(context_query)
        
        # 2. Expanded Knowledge Gap Detection (only if allowed)
        if allow_web_search:
            dont_know_phrases = [
                "not mentioned in the context", 
                "don't have information", 
                "not found", 
                "cannot find",
                "do not have enough information",
                "i'm sorry, but i don't have"
            ]
            is_empty = any(phrase in str(response).lower() for phrase in dont_know_phrases)
            
            if is_empty:
                print("[italic yellow]Knowledge gap detected. Searching the web...[/italic yellow]")
                with DDGS() as ddgs:
                    search_results = list(ddgs.text(f"{query_text} linux guide documentation", max_results=3))
                    if search_results:
                        top_url = search_results[0]['href']
                        print(f"[bold green]Found relevant source:[/bold green] {top_url}")
                        return {"action": "crawl_and_retry", "url": top_url}
        
        return response
    except Exception as e:
        logger.error(f"Failed to query index: {e}")
        raise
