import os
from dotenv import load_dotenv
from llama_index.embeddings.gemini import GeminiEmbedding

load_dotenv()
model_name = os.getenv("EMBEDDING_MODEL_NAME")
print(f"Testing model: {model_name}")

embed_model = GeminiEmbedding(model_name=model_name)
embedding = embed_model.get_text_embedding("test")
print(f"Dimension: {len(embedding)}")
