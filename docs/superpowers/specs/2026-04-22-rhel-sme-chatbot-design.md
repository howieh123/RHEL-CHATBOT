# Design Doc: RHEL SME Chatbot (Hybrid RAG)

## 1. Overview
The **RHEL SME Chatbot** is a Python-based CLI application designed to act as a Red Hat Enterprise Linux (RHEL) Subject Matter Expert. It uses a Hybrid RAG (Retrieval-Augmented Generation) architecture to provide accurate, version-specific advice for RHEL 8 and RHEL 9, citing official documentation and learning from user corrections.

## 2. Goals & Success Criteria
- **Expertise:** Provide accurate technical answers for RHEL 8 and RHEL 9.
- **Precision:** Always include exact, copy-pasteable terminal commands in code blocks.
- **Trustworthiness:** Cite official Red Hat documentation for every answer.
- **Adaptability:** Learn from user corrections to prevent repeating errors.
- **CLI Experience:** Professional, syntax-highlighted terminal interface.

## 3. Architecture & Tech Stack
- **Language:** Python 3.14+
- **Orchestration:** **LlamaIndex** (for advanced RAG and data management).
- **LLM (Cloud):** **Google Gemini 1.5 Pro/Flash** (via API).
- **Vector Database (Local):** **Qdrant** (local storage for documentation and corrections).
- **Scraping:** **Crawl4AI** (modern, markdown-optimized web crawler).
- **CLI Interface:** **Rich** (for terminal styling and syntax highlighting).
- **Embedding Model:** `text-embedding-004` (Gemini) or a local alternative (e.g., `BAAI/bge-small-en-v1.5`).

## 4. Implementation Details

### 4.1. Data Ingestion Pipeline
- **Crawler:** Targets official Red Hat Documentation sitemaps for RHEL 8 and RHEL 9.
- **Cleaner:** Strips HTML boilerplate and converts content to clean Markdown.
- **Chunking:** **Semantic Chunking** using LlamaIndex to preserve technical context (e.g., keeping steps of a procedure together).
- **Metadata:** Each chunk is tagged with `version` (8 or 9), `source_url`, and `category` (e.g., Networking, Security).

### 4.2. Retrieval Strategy
- **Hybrid Search:** Combines vector (semantic) search with keyword (exact match) search for commands like `nmcli` or `firewalld`.
- **Sub-Question Querying:** Splits complex cross-version questions into targeted searches for RHEL 8 and RHEL 9 separately.
- **System Prompt:** Instructs the LLM to behave as a **Certified Red Hat Architect (RHCA)**, prioritizing official docs and always providing exact commands.

### 4.3. Feedback & Correction Loop (The "Golden Layer")
- **Correction Store:** A separate high-priority collection in Qdrant for user-provided facts.
- **Workflow:** Users can use `/correct` in the CLI to override the bot's current knowledge.
- **Prioritization:** The bot searches the "User Corrections" collection first. If a match is found, it overrides the official documentation.

### 4.4. CLI Interface Features
- **Markdown Rendering:** Answers are rendered with full formatting.
- **Source Links:** URLs to official docs appear at the end of each response.
- **Syntax Highlighting:** Bash commands and configuration files use proper terminal color schemes.

## 5. Testing & Validation
- **RAG Evaluation Suite:** A set of 10 "Expert Level" questions across RHEL 8 and 9 to verify retrieval accuracy.
- **Correction Persistence Test:** Verify that a `/correct` command updates the bot's future answers for that specific topic.

## 6. Project Structure
```text
rhel-chatbot/
├── data/               # Local Qdrant storage & cache
├── docs/               # Project documentation
├── src/
│   ├── ingestion/      # Crawler and indexing logic
│   ├── engine/         # LlamaIndex RAG and feedback logic
│   ├── cli/            # Rich terminal interface
│   └── main.py         # Entry point
├── tests/              # Evaluation suite
└── requirements.txt
```
