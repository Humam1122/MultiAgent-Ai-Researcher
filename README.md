# Multi-Agent AI Research System

Production-grade autonomous research platform built with **LangChain 1.x** (June 2026), **LangGraph 1.0**, **FastAPI**, and a **React 19** frontend.

## Features

- **Multi-Agent Architecture**: Search Agent (create_agent), Reader Agent (create_agent), Research Chain (LCEL), Critic Chain (LCEL)
- **Multi-Provider LLM Support**: Groq (default), OpenAI, Gemini, Mistral, Anthropic, OpenRouter
- **Dynamic Model Factory**: Switch providers via environment variable only
- **Modern Tool Calling**: Tavily web search + custom BeautifulSoup scraper
- **Clean Architecture**: Pydantic v2, type hints, logging, error handling
- **ChatGPT-like UI**: Dark theme, sidebar history, progress panel, Markdown + code blocks, source citations
- **Streaming Support**: Progress updates via SSE

## Project Structure

```
.
├── backend/
│   ├── agents/
│   │   ├── search_agent.py
│   │   └── reader_agent.py
│   ├── chains/
│   │   ├── research_chain.py
│   │   └── critic_chain.py
│   ├── tools/
│   │   ├── web_search.py
│   │   └── scrape_url.py
│   ├── llm/
│   │   └── factory.py
│   ├── pipeline/
│   │   └── research_pipeline.py
│   ├── api/
│   │   └── routes.py
│   ├── schemas/
│   │   └── research.py
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── store/
│   │   ├── services/
│   │   ├── types/
│   │   ├── App.tsx
│   │   └── ...
│   ├── package.json
│   └── ...
└── README.md
```

## Setup Instructions

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env` from `.env.example` and add your keys:

```env
GROQ_API_KEY=your_key
TAVILY_API_KEY=your_key
ACTIVE_PROVIDER=groq
ACTIVE_MODEL=llama-3.3-70b-versatile
```

### 2. Frontend

```bash
cd frontend
npm install
```

### 3. Run

**Terminal 1 (Backend):**
```bash
cd backend
python main.py
```

**Terminal 2 (Frontend):**
```bash
cd frontend
npm run dev
```

Open http://localhost:5173

## API Endpoints

- `POST /api/research` — Full research (returns report + feedback + sources)
- `POST /api/research/stream` — Streaming progress + result
- `GET /api/providers` — List models
- `GET /api/health`

## Production Notes

- Use LangSmith for tracing
- Add rate limiting and authentication in production
- Deploy backend with Uvicorn + Gunicorn or Docker
- Frontend can be deployed to Vercel/Netlify
- Monitor token usage and implement caching for repeated topics

## Adding New Models

Simply update `PROVIDER_MODELS` in `llm/factory.py` and set `ACTIVE_PROVIDER` / `ACTIVE_MODEL`.

No agent code changes required.

---

Built with modern LangChain 1.x patterns only (create_agent, init_chat_model, LCEL, @tool). No deprecated APIs used.
