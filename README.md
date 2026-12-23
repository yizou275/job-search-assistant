# job-search-assistant

A personal project that reads a job description and helps decide whether to apply. See `docs/product-spec.md`.

**Status:** the job description is analyzed by the Claude API. Company info comes from the model's own knowledge and is not verified; web search is not connected.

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

## Claude API access

Each analysis calls the Claude API and is billed to your Claude Console account. Before starting the backend, use one of:

- `ant auth login` (browser sign-in with the [`ant` CLI](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)), or
- `export ANTHROPIC_API_KEY=...` in the terminal that runs the backend. If set, it takes precedence over the sign-in.

The default model is `claude-opus-5-5`; set `ASSISTANT_MODEL` to use another.

The job description and the profile's education, work authorization, and preferred locations are sent to the API.

## Run the frontend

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

## Future improvements

- Look into analysis latency (a request takes several seconds).
