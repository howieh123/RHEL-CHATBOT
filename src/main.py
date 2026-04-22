import sys
import os
import asyncio
from dotenv import load_dotenv
from llama_index.core import Settings, Document, VectorStoreIndex, StorageContext
from llama_index.llms.gemini import Gemini
from llama_index.embeddings.gemini import GeminiEmbedding
from llama_index.vector_stores.qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from src.cli.ui import print_response, ask_query
from src.engine.rag import create_index, query_engine
from src.engine.feedback import store_correction
from src.engine.storage import get_qdrant_client
from src.ingestion.crawler import fetch_rhel_page

load_dotenv()

# Initialize LlamaIndex Settings
Settings.llm = Gemini(model_name=os.getenv("GENAI_MODEL_NAME", "models/gemini-1.5-pro"))
Settings.embed_model = GeminiEmbedding(model_name=os.getenv("EMBEDDING_MODEL_NAME", "models/text-embedding-004"))

def process_correction_workflow(client: QdrantClient) -> None:
    """Handles the user correction feedback loop."""
    user_query = ask_query("Original query (for context)")
    correction = ask_query("Correction")
    if user_query and correction:
        store_correction(user_query, correction, client)
        print_response("Correction stored.")

async def main_loop() -> None:
    """Main application interaction loop."""
    qdrant_path = "./data/qdrant"
    os.makedirs(qdrant_path, exist_ok=True)
    client = get_qdrant_client(path=qdrant_path)
    
    collection_name = os.getenv("QDRANT_DOCS_COLLECTION", "rhel_docs")
    
    if not client.collection_exists(collection_name):
        print_response(f"Index '{collection_name}' not found.")
        url = ask_query("Please enter a RHEL documentation URL to crawl and build the index")
        if not url:
            print_response("No URL provided. Exiting.")
            return
        
        print_response(f"Crawling {url}...")
        markdown = await fetch_rhel_page(url)
        if not markdown:
            print_response("Failed to fetch content. Exiting.")
            return
            
        index = create_index([Document(text=markdown)], client, collection_name=collection_name)
        print_response("Index created successfully.")
    else:
        # Load existing index
        vector_store = QdrantVectorStore(client=client, collection_name=collection_name)
        storage_context = StorageContext.from_defaults(vector_store=vector_store)
        index = VectorStoreIndex.from_vector_store(vector_store, storage_context=storage_context)
        print_response(f"Loaded existing index from '{collection_name}'.")

    print("Welcome to RHEL SME Chatbot. Type '/correct' to provide feedback on last query.")
    
    last_query: str = ""
    
    while True:
        query = ask_query()
        if query == "exit" or query is None:
            break
            
        if query == "/correct":
            if not last_query:
                print_response("No query to correct.")
                continue
            process_correction_workflow(client)
            continue
        
        try:
            response = query_engine(index, query, client)
            print_response(str(response))
            last_query = query
        except Exception as e:
            print_response(f"An error occurred during retrieval: {e}")

def main() -> None:
    """Main entry point for the RHEL SME Chatbot CLI."""
    try:
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)

if __name__ == "__main__":
    main()
