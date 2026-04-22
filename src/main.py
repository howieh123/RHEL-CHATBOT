import sys
from qdrant_client import QdrantClient
from src.cli.ui import print_response, ask_query
from src.engine.rag import create_index, query_engine
from src.engine.feedback import store_correction

def process_correction_workflow(client: QdrantClient) -> None:
    """Handles the user correction feedback loop."""
    user_query = ask_query("Original query (for context)")
    correction = ask_query("Correction")
    if user_query and correction:
        store_correction(user_query, correction, client)
        print_response("Correction stored.")

def main_loop() -> None:
    """Main application interaction loop."""
    client = QdrantClient(":memory:")
    from llama_index.core import Document
    index = create_index([Document(text="RHEL is a Linux distribution developed by Red Hat.")], client)
    
    print("Welcome to RHEL SME Chatbot. Type '/correct' to provide feedback on last query.")
    
    last_query: str = ""
    
    while True:
        query = ask_query()
        if query == "exit":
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
    main_loop()

if __name__ == "__main__":
    main()
