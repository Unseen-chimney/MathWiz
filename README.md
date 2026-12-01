# MathWiz

A multi agent math tutor that sends each question to a specialist agent and grounds its answers in textbook passages retrieved with RAG.

## Features
- **Agent routing:** an orchestrator checks each question against keyword based agent capabilities and routes it to an Algebra, Calculus or Statistics agent, falling back to a General Math agent.
- **Retrieval augmented generation:** PDFs are split into overlapping chunks (default 500 / 50), embedded with `all-MiniLM-L6-v2`, and stored in a persistent ChromaDB collection. The top matching chunks are added to the agent's prompt.
- **Step by step answers:** each agent prompts the LLM for a worked solution, then runs a reflection pass on its answer.
- **Multiple LLM providers:** OpenAI (including OpenRouter keys), Anthropic and Gemini clients behind one service. If no key is set or a call fails, it returns a mock response, so the app still runs.
- **Conversation memory:** a SQLAlchemy state manager (SQLite by default, 11 tables) stores users, conversations, messages, task results and reflections, and feeds the last few messages back in as context.
- **Two interfaces:**
  - Streamlit UI with Ask, Conversation History, Analytics and State Management tabs, and a sidebar for choosing the provider and model.
  - FastAPI REST API.
- **Textbooks included:** Calculus, College Algebra and Statistics PDFs in `MathWiz/textbooks/`.

## Tech stack
Python, FastAPI, Uvicorn, Pydantic, Streamlit, SQLAlchemy (SQLite), ChromaDB, sentence-transformers, PyPDF2, and the OpenAI, Anthropic and Google Generative AI SDKs.

## Setup
```bash
cd MathWiz
python -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt
# optional extras (commented out in requirements.txt):
pip install chromadb sentence-transformers PyPDF2   # RAG and PDF indexing
pip install openai anthropic google-generativeai    # whichever LLM you use
cp .env.example .env                # add at least one API key, or run in mock mode
```

Run the Streamlit UI:
```bash
streamlit run streamlit_app.py      # http://localhost:8501
```

Or run the API:
```bash
python main.py                      # http://localhost:8000/docs
```

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/ask` | Solve a question (`question`, `user_id`, optional `convo_id`) |
| GET | `/api/v1/agents` | List agents and their capabilities |
| POST | `/api/v1/pdf/upload` | Chunk and index a PDF by path for RAG |
| POST | `/api/v1/feedback` | Acknowledge feedback (not stored yet) |
| GET | `/api/v1/health` | Health check |

Environment variables (see `.env.example`): `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `DEFAULT_LLM_MODEL`, `DATABASE_URL`, `VECTOR_DB_PATH`, `EMBEDDING_MODEL`, `CHUNK_SIZE`, `CHUNK_OVERLAP`.

## What I built
I designed and built MathWiz on my own: the orchestrator and four agents, the PDF chunking and ChromaDB retrieval pipeline, the provider independent LLM service with its mock fallback, the SQLAlchemy state manager, the FastAPI routes, and the Streamlit interface.
