from qdrant_client import QdrantClient
from src.engine.feedback import store_correction, get_corrections

def test_semantic_feedback():
    client = QdrantClient(":memory:")
    query = "How to install RHEL?"
    correction = "Use the Red Hat Subscription Manager."
    
    store_correction(query, correction, client)
    
    query2 = "What is RHEL?"
    correction2 = "RHEL is Red Hat Enterprise Linux."
    store_correction(query2, correction2, client)
    
    # Same query works
    print(f"Query: '{query}' -> Corrections: {get_corrections(query, client)}")
    
    # Semantically similar to query 1, but different length
    similar_query = "What is the procedure to install Red Hat Enterprise Linux?"
    # We expect this to return correction 1, but with random embeddings, it will probably return something random or based on proximity in random space.
    print(f"Query: '{similar_query}' -> Corrections: {get_corrections(similar_query, client)}")

if __name__ == "__main__":
    test_semantic_feedback()
