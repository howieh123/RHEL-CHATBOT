import sys
import os
from typing import Optional
from qdrant_client import QdrantClient
from src.cli.ui import print_response, ask_query
from src.engine.rag import create_index, query_engine
from src.engine.feedback import store_correction

def main() -> None:
    """Main entry point for the RHEL SME Chatbot CLI."""
    try:
        client = QdrantClient(":memory:")
        from llama_index.core import Document
        index = create_index([Document(text="RHEL is a Linux distribution developed by Red Hat.")], client)
        
        print("Welcome to RHEL SME Chatbot. Type '/correct' to provide feedback on last query.")
        
        last_query: str = ""
        
        while True:
            try:
                query = ask_query()
                if query == "exit":
                    break
                    
                if query == "/correct":
                    if not last_query:
                        print_response("No query to correct.")
                        continue
                    
                    # Update: Using sub-prompt for correction
                    user_query = ask_query("Original query (for context)")
                    correction = ask_query("Correction")
                    store_correction(user_query, correction, client)
                    print_response("Correction stored.")
                    continue
                
                # Global try-except for RAG operations
                try:
                    response = query_engine(index, query, client)
                    print_response(str(response))
                    last_query = query
                except Exception as e:
                    print_response(f"An error occurred during retrieval: {e}")
            
            except KeyboardInterrupt:
                print("\nExiting...")
                sys.exit(0)
                
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)

if __name__ == "__main__":
    main()
