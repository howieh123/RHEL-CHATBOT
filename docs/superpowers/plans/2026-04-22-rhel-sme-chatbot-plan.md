# RHEL SME Chatbot Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python CLI chatbot that acts as a RHEL 8/9 SME using Hybrid RAG (LlamaIndex + Qdrant + Gemini).

**Architecture:** A modular pipeline including a web crawler (Crawl4AI), a local vector database (Qdrant) for both documentation and user corrections, and a LlamaIndex-powered RAG engine with a "Golden Layer" for feedback.

**Tech Stack:** Python 3.14, LlamaIndex, Qdrant, Google Gemini, Crawl4AI, Rich.

---

### Task 1: Environment & Dependencies Setup

**Files:**
- Create: `requirements.txt`
- Create: `.env.example`

- [ ] **Step 1: Create requirements.txt**
```text
llama-index
llama-index-llms-gemini
llama-index-embeddings-gemini
llama-index-vector-stores-qdrant
qdrant-client
crawl4ai
rich
python-dotenv
pytest
```

- [ ] **Step 2: Create .env.example**
```text
GOOGLE_API_KEY=your_api_key_here
QDRANT_URL=http://localhost:6333
```

- [ ] **Step 3: Install dependencies**
Run: `source .venv/bin/activate && pip install -r requirements.txt`

- [ ] **Step 4: Commit**
Run: `git add requirements.txt .env.example && git commit -m "chore: initial dependencies and env setup"`

---

### Task 2: Qdrant Local Setup & Connection

**Files:**
- Create: `src/engine/storage.py`
- Test: `tests/test_storage.py`

- [ ] **Step 1: Write storage connection test**
```python
import pytest
from src.engine.storage import get_qdrant_client

def test_qdrant_connection():
    client = get_qdrant_client(location=":memory:")
    assert client is not None
```

- [ ] **Step 2: Implement storage connection**
```python
from qdrant_client import QdrantClient

def get_qdrant_client(location=":memory:"):
    return QdrantClient(location=location)
```

- [ ] **Step 3: Run test**
Run: `pytest tests/test_storage.py`

- [ ] **Step 4: Commit**
Run: `git add src/engine/storage.py tests/test_storage.py && git commit -m "feat: add qdrant storage client helper"`

---

### Task 3: Ingestion Pipeline (Scraping & Cleaning)

**Files:**
- Create: `src/ingestion/crawler.py`
- Test: `tests/test_crawler.py`

- [ ] **Step 1: Write crawler mock test**
```python
import pytest
from src.ingestion/crawler import clean_html

def test_clean_html():
    html = "<html><body><h1>RHEL 9 Guide</h1><p>Test content.</p></body></html>"
    cleaned = clean_html(html)
    assert "# RHEL 9 Guide" in cleaned
```

- [ ] **Step 2: Implement HTML cleaning**
```python
import re

def clean_html(html: str) -> str:
    # Simple regex-based cleaning for now, Crawl4AI will handle the heavy lifting
    content = re.sub(r'<[^>]+>', '', html)
    return content.strip()
```

- [ ] **Step 3: Commit**
Run: `git add src/ingestion/crawler.py tests/test_crawler.py && git commit -m "feat: add basic html cleaning logic"`

---

### Task 4: LlamaIndex RAG Engine Core

**Files:**
- Create: `src/engine/rag.py`
- Test: `tests/test_rag.py`

- [ ] **Step 1: Implement RAG Engine initialization**
```python
from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.vector_stores.qdrant import QdrantVectorStore

def create_index(documents, client, collection_name="rhel_docs"):
    vector_store = QdrantVectorStore(client=client, collection_name=collection_name)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    return VectorStoreIndex.from_documents(documents, storage_context=storage_context)
```

- [ ] **Step 2: Commit**
Run: `git add src/engine/rag.py && git commit -m "feat: add llama-index rag core"`

---

### Task 5: Feedback Loop (Golden Layer)

**Files:**
- Modify: `src/engine/rag.py`
- Create: `src/engine/feedback.py`

- [ ] **Step 1: Implement Correction Storage**
```python
def store_correction(query, correct_answer, client):
    # Store user correction in a separate 'corrections' collection
    pass
```

- [ ] **Step 2: Commit**
Run: `git add src/engine/feedback.py && git commit -m "feat: add feedback storage logic"`

---

### Task 6: CLI Interface (Rich)

**Files:**
- Create: `src/cli/ui.py`
- Create: `src/main.py`

- [ ] **Step 1: Implement basic CLI loop**
```python
from rich.console import Console
from rich.prompt import Prompt

console = Console()

def main():
    console.print("[bold blue]RHEL SME Chatbot[/bold blue]")
    while True:
        query = Prompt.ask("Ask RHEL")
        if query == "/exit": break
        console.print(f"Thinking about: {query}...")

if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Commit**
Run: `git add src/cli/ui.py src/main.py && git commit -m "feat: add initial cli interface"`
