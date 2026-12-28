# Gift Recommender (FastAPI + hosted open-source LLM, India)

## Run locally
1. Get a free API key (Groq: https://console.groq.com/keys), no card needed.
2. `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`
3. `export LLM_API_KEY=... ` (see `.env.example` for other providers)
4. `.venv/bin/uvicorn app.main:app --reload` -> http://localhost:8000
5. Tests: `.venv/bin/python -m pytest -q tests_filters.py`

## Deploy (Render / Railway / Fly / HF Spaces)
Push the repo, deploy the Dockerfile, and set `LLM_API_KEY`, `LLM_BASE_URL`, `GIFT_MODEL` as secrets.

## Live Demo
https://personalised-gift-recommender.onrender.com/
