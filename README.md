# Linux SME Chatbot (Hybrid RAG)

A professional Python-based CLI chatbot that acts as a **Senior Linux Systems Architect**. It uses a Hybrid RAG (Retrieval-Augmented Generation) architecture to provide precise, authoritative answers about Linux commands, shell scripting, and system administration.

## 🚀 Features

-   **Expert Knowledge:** Ingests official documentation (RHEL, Linux Kernel, Man pages) to provide technical precision.
-   **Self-Healing Knowledge Base:** If the bot doesn't know an answer, it automatically searches the web, crawls the most relevant source, and adds it to the local database for future use.
-   **Golden Layer Feedback:** Use the `/correct` command to override the bot with your own verified facts. It will prioritize your corrections in future answers.
-   **Deep Crawling:** Multi-page documentation crawler optimized for JavaScript-heavy technical sites.
-   **Persistent Local Storage:** Uses **Qdrant** for local vector storage, ensuring your expert knowledge base grows over time.
-   **Professional CLI:** Syntax-highlighted commands and formatted Markdown responses using the `Rich` library.

## 🛠️ Tech Stack

-   **Language:** Python 3.13+
-   **Orchestration:** [LlamaIndex](https://www.llamaindex.ai/)
-   **LLM & Embeddings:** Google Gemini 2.0 Flash / Gemini Embedding
-   **Vector Database:** [Qdrant](https://qdrant.tech/) (Local persistent mode)
-   **Web Scraping:** [Crawl4AI](https://crawl4ai.com/)
-   **Web Discovery:** DuckDuckGo Search (DDGS)

## 📋 Prerequisites

-   Python 3.13 or higher
-   Google Cloud API Key (for Gemini)

## ⚙️ Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/howieh123/RHEL-CHATBOT.git
    cd RHEL-CHATBOT
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    playwright install
    ```

4.  **Configure environment variables:**
    Copy `.env.example` to `.env` and add your `GOOGLE_API_KEY`:
    ```bash
    cp .env.example .env
    ```

## 🎮 Usage

Run the chatbot from the project root:

```bash
python -m src.main
```

### Commands

-   **Ask Questions:** Just type your Linux technical question.
-   **`/crawl`:** Manually provide a URL to ingest specific documentation.
-   **`/correct`:** Correct the bot's last answer to improve its future performance.
-   **`exit`:** Close the chatbot.

## 📁 Project Structure

```text
RHEL-Chatbot/
├── data/               # Persistent Qdrant storage
├── src/
│   ├── ingestion/      # Deep Crawler & Cleaning logic
│   ├── engine/         # RAG Engine, Feedback Loop & Rate Limiting
│   ├── cli/            # Rich Terminal UI
│   └── main.py         # App Entry Point
├── tests/              # Full Test Suite
└── requirements.txt    # Project Dependencies
```
