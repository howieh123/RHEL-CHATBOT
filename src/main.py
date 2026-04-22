import sys
import os
from qdrant_client import QdrantClient
from src.cli.ui import print_response, ask_query
from src.engine.rag import create_index, query_engine
from src.engine.feedback import store_correction

# Ensure we have docs to index or handle empty
def main():
    client = QdrantClient(":memory:")
    # Assuming documents are prepared or we start with empty index
    # We'll just create an empty index for this CLI demo as per requirements
    # In a real app, you'd ingest documents here.
    from llama_index.core import Document
    index = create_index([Document(text="RHEL is a Linux distribution developed by Red Hat.")], client)
    
    print("Welcome to RHEL SME Chatbot. Type '/correct' to provide feedback on last query.")
    
    last_query = ""
    
    while True:
        query = ask_query()
        if query == "exit":
            break
            
        if query == "/correct":
            if not last_query:
                print_response("No query to correct.")
                continue
            
            correction = ask_query()
            store_correction(last_query, correction, client)
            print_response("Correction stored.")
            continue
            
        response = query_engine(index, query, client)
        print_response(str(response))
        last_query = query

if __name__ == "__main__":
    main()
