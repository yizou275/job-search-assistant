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

## CI

GitHub Actions (`.github/workflows/ci.yml`) runs the backend tests and the frontend build on every pull request and every push to `main`. It needs no API key, because the tests replace the model call.

## Future improvements

- Look into analysis latency (a request takes several seconds).
- Describe the role's "vibe": what kind of person the posting is looking for, for example mission-driven, fast builder, deeply technical, comfortable with ambiguity, experienced in a specific stack, or heavy use of AI coding tools. Start by collecting the phrases in real postings that signal each one, and quote them in the result.
- Screen many job descriptions at once and rank them, with blockers such as no sponsorship clearly marked.
- Show a company's sponsorship record (public statements, historical H-1B data) next to the company web search. Treat it as background information that does not override the posting.
- Suggest which resume version and saved short answers to use, and what to edit, based only on real experience. Keep resumes and answers out of the repository.
- Review what the Python tests actually check. The code and its tests were both written by an AI assistant, so they can share blind spots; cross-check them by hand and, where useful, with another AI.
