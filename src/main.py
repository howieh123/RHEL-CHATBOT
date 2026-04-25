import sys
import os
import asyncio
from dotenv import load_dotenv
from llama_index.core import Settings, Document, VectorStoreIndex, StorageContext
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.vector_stores.qdrant import QdrantVectorStore
from qdrant_client import QdrantClient, AsyncQdrantClient
from src.cli.ui import print_response, ask_query
from src.engine.rag import create_index, query_engine
from src.engine.feedback import store_correction
from src.engine.storage import get_qdrant_client, get_async_qdrant_client
from src.ingestion.crawler import crawl_rhel_book
from src.ingestion.local import ingest_local_files

load_dotenv()

# Initialize LlamaIndex Settings
Settings.llm = GoogleGenAI(model=os.getenv("GENAI_MODEL_NAME", "models/gemini-2.0-flash"))
Settings.embed_model = GoogleGenAIEmbedding(model_name=os.getenv("EMBEDDING_MODEL_NAME", "models/gemini-embedding-001"))

# Rate limiting for embeddings
Settings.embed_batch_size = 1  # Process one document at a time to stay under free tier limits

async def process_correction_workflow(aclient: AsyncQdrantClient) -> None:
    """Handles the user correction feedback loop."""
    user_query = ask_query("Original query (for context)")
    correction = ask_query("Correction")
    if user_query and correction:
        await store_correction(user_query, correction, aclient)
        print_response("Correction stored.")

async def main_loop() -> None:
    """Main application interaction loop."""
    qdrant_path = "./data/qdrant"
    os.makedirs(qdrant_path, exist_ok=True)
    
    # Use ONLY the async client to avoid locking conflicts
    aclient = get_async_qdrant_client(path=qdrant_path)
    
    collection_name = os.getenv("QDRANT_DOCS_COLLECTION", "rhel_docs")
    
    # aclient methods are coroutines
    if not await aclient.collection_exists(collection_name):
        print_response(f"Index '{collection_name}' not found.")
        url = ask_query("Please enter a RHEL documentation URL to crawl and build the index")
        if not url:
            print_response("No URL provided. Exiting.")
            return
        
        print_response(f"Crawling {url}...")
        documents = await crawl_rhel_book(url)
        if not documents:
            print_response("Failed to fetch content. Exiting.")
            return
            
        # Pass the documents (which already have metadata) directly to create_index
        index = await create_index(documents, aclient=aclient, collection_name=collection_name)
        print_response(f"Index created successfully with {len(documents)} source pages.")
    else:
        # Load existing index with the async client
        vector_store = QdrantVectorStore(
            aclient=aclient, 
            collection_name=collection_name
        )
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
            # Make correction workflow async
            await process_correction_workflow(aclient)
            continue
        if query == "/crawl":
            new_url = ask_query("Enter a new URL to ingest")
            if new_url:
                depth_str = ask_query("Max pages to crawl? (default 50)")
                try:
                    max_p = int(depth_str) if depth_str and depth_str.isdigit() else 50
                except:
                    max_p = 50

                print_response(f"Crawling {new_url} (Depth: {max_p})...")
                new_docs = await crawl_rhel_book(new_url, max_pages=max_p)
                if new_docs:
                    for doc in new_docs:
                        await index.ainsert(doc)
                    print_response(f"Added {len(new_docs)} documents to the index.")
            continue

        if query == "/knowledge":
            print_response("Querying Knowledge Base Scope...")
            results = await aclient.scroll(
                collection_name=os.getenv("QDRANT_DOCS_COLLECTION", "rhel_docs"),
                limit=100,
                with_payload=True
            )
            points = results[0]
            sources = set()
            for p in points:
                if "source" in p.payload:
                    sources.add(p.payload["source"])
            
            if sources:
                print_response("Your bot is an expert in the following sources:")
                for s in sorted(sources):
                    print(f" - {s}")
                print(f"\nTotal unique sources: {len(sources)}")
            else:
                print_response("No specific sources found.")
            continue

        if query == "/ingest":
            local_path = ask_query("Enter a local file or directory path to ingest")
            if local_path:
                print_response(f"Ingesting files from {local_path}...")
                local_docs = ingest_local_files(local_path)
                if local_docs:
                    for doc in local_docs:
                        await index.ainsert(doc)
                    print_response(f"Added {len(local_docs)} documents to the index.")
                else:
                    print_response("No compatible files found or error during ingestion.")
            continue

        try:
            # Use await for the async query engine
            response = await query_engine(index, query, aclient=aclient)

            # Handle Automatic Self-Healing
            if isinstance(response, dict) and response.get("action") == "crawl_and_retry":
                new_url = response["url"]
                print_response(f"Auto-ingesting new knowledge from: {new_url}...")
                # Increase depth to 10 pages for better knowledge capture
                new_docs = await crawl_rhel_book(new_url, max_pages=10) 
                if new_docs:
                    for doc in new_docs:
                        # Use the document object directly
                        await index.ainsert(doc)
                    print_response("Knowledge base updated. Re-answering query...")
                    # Disable web search for the second attempt to prevent infinite loops
                    response = await query_engine(index, query, aclient=aclient)

            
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
