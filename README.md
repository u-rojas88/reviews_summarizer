## Amazon Reviews Summarizer

A full-stack app that loads Amazon product reviews from a JSONL dataset, summarizes pros/cons using a local transformer model (Falconsai/text_summarization), generates a short human-style summary and sentiment score, and stores results in SQLite.

### Stack
- Backend: FastAPI (Python), SQLModel/SQLite, Transformers
- AI Model: Falconsai/text_summarization (T5-based) via local transformers pipeline
- Frontend: React (TypeScript) with Vite
- Dataset: Amazon reviews in JSONL format

### Project Structure

```
backend/
  app/
    main.py                   # FastAPI app factory and CORS
    api/
      __init__.py
      analyze.py              # Endpoints: analyze by ASIN, history, product detail
    core/
      settings.py             # Typed settings via BaseSettings
    db/
      __init__.py
      models.py               # SQLModel entities: Product, Review, Summary
      session.py              # Engine/session helpers and init
    services/
      scrape_amazon.py        # Load reviews from JSONL dataset by ASIN
      llama_client.py         # Local transformer pipeline for summarization
frontend/
  index.html                  # App root
  package.json                # Scripts/deps
  tsconfig.json               # TS config
  vite.config.ts              # Vite config
  src/
    main.tsx                  # Entry point
    App.tsx                   # UI: URL form + results
    api.ts                    # Typed API client
.env.example                  # Sample env vars
requirements.txt              # Python deps
Makefile                      # Helpful dev commands
```

### Setup

1) Environment

Copy `.env.example` to `.env` and set values:

```
cp .env.example .env
```

2) Backend

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.app.main:app --reload
```

3) Frontend

```
cd frontend
npm install
npm run dev -- --host
```

Open the dev server URL shown in the terminal.

### Configuration

- `HF_MODEL_ID`: Hugging Face model ID for local inference (default: `Falconsai/text_summarization`)
- `DATASET_URL`: Path to JSONL file containing Amazon reviews (default: `/app/backend/app/Gift_Cards_test.jsonl`)
- `BACKEND_CORS_ORIGINS`: Comma-separated origins for the frontend dev server

### Data Model

- Product: id, url (stores ASIN), title, created_at
- Review: id, product_id, title, body, rating, author, created_at
- Summary: id, product_id, pros, cons, summary, sentiment_score, created_at

### Notes on Dataset

- The app loads reviews from a JSONL dataset file. Each line should be a JSON object with fields: `asin` (product identifier), `title`, `text`, `rating`, and `user_id`.
- The `url` parameter in the analyze endpoint is actually used as an ASIN (Amazon Standard Identification Number) to filter reviews from the dataset.
- The dataset file path is configurable via the `DATASET_URL` environment variable.
- Models are downloaded and cached locally on first use (typically in `~/.cache/huggingface/hub/`).

### Good Practices Followed

- Separation of concerns (API layer, services, data access)
- Typed settings and dependency injection-friendly services
- Local model inference (no external API dependencies)
- Efficient model caching (pipeline loaded once, reused)
- Minimal, explicit dependencies
- Small, cohesive modules and clear naming


