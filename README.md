# job-search-assistant

A personal project that reads a job description and helps decide whether to apply. See `docs/product-spec.md`.

**Status:** skeleton. The verdict logic works, but the assessment it runs on is fixed placeholder data; no LLM is called yet.

## Setup

Requires Python 3.11+ and Node 20.19+ or 22.12+.

```bash
cp data/profile.example.json data/profile.json  # then edit; this file is ignored by git
```

Backend:

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/uvicorn app.main:app --reload
```

Frontend, in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## Other commands

```bash
cd backend && .venv/bin/python -m app.cli path/to/jd.txt
```

```bash
cd backend && .venv/bin/python -m pytest
```
