# IS373 Review 3 - Checked Release

Application version: **0.2.0**

This repository contains the portfolio and employee-scheduling RAG prototype.
`REVIEW3.md` records requirement-by-requirement evidence, test results, and
limitations for this checked release.

This project is a compact FastAPI application that serves:

- A personal portfolio for a Web Application Developer target role
- A portfolio section focused on backend development and relational databases
- A source-grounded employee scheduling database assistant
- SQLite storage for documented source chunks
- Optional OpenAI-generated answers

## Portfolio

The portfolio preserves a lightweight, dependency-free HTML/CSS/JavaScript
design and is served from `index.html`. It includes navigation, introduction,
project case studies, career research, contact information, and the RAG
interface.

Career and project claims are intentionally limited to available evidence. The
Authentic employer posting was checked on December 11, 2026 and is used only
for role research, not as a claim of eligibility, application, or employment.

## Scheduling Database Assistant

The application imports five course-created fictional employee-scheduling schema notes from `sources.json`. At startup, `main.py` stores each record in SQLite with:

- Stable source ID
- Version
- Heading
- Passage text
- Source title
- Source type
- Citation label
- Section

`GET /api/sources` returns the stored records. `POST /api/ask` retrieves up to two passages using simple keyword ranking and returns source metadata with the answer.

The RAG behavior has three explicit answer types:

- `ai-generated`: retrieved passages were sent to a configured OpenAI chat model
- `extractive-fallback`: no API key was configured, so one retrieved passage is returned directly
- `no-evidence`: no relevant passage was found or the question was outside the source scope

The retrieval implementation is intentionally simple. Keyword matching can miss paraphrases or return irrelevant passages. The source collection is fictional and is documented as fictional rather than as verified operational scheduling policy.

### Live AI generation status

The optional OpenAI integration remains in the application, but successful live AI generation is unfinished and unverified. A prior live attempt returned HTTP 400; the exact provider cause was not established. The current local server is intentionally running without `OPENAI_API_KEY`, so it uses the extractive fallback and does not make paid model requests. Automated model tests are mocked and do not establish live API access.

## Run locally on Windows PowerShell

From the project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --port 8000
```

Open `http://localhost:8000`.

Extractive fallback works without credentials. To enable actual model generation, set the key only in your private shell environment before startup:

```powershell
$env:OPENAI_API_KEY="your-server-only-key"
$env:OPENAI_MODEL="gpt-4o-mini"
.\.venv\Scripts\python.exe -m uvicorn main:app --port 8000
```

Never commit `.env` files or API keys.

Stop the server with `Ctrl+C`.

## Run tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The tests use a temporary SQLite database and disable the in-memory rate limiter. OpenAI calls are mocked; tests do not consume an API key or make a paid request.

See `checks.txt` for the actual local test output. GitHub Actions runs the same
suite on pushes and pull requests targeting `main`; the actual CI run status is
recorded in [REVIEW3.md](REVIEW3.md).

## API endpoints

- `GET /` - portfolio and RAG interface
- `GET /api/health` - service health response
- `GET /api/sources` - imported source chunks
- `POST /api/ask` - retrieve passages and optionally generate a model answer
- `POST /api/import` - intentionally absent; imports happen only from `sources.json` at startup

`POST /api/ask` is limited to a configurable number of requests per minute. The default is 10 requests per 60-second IP window. Configure it with `SCHEDULING_RATE_LIMIT`.

## Docker

Build and run locally:

```powershell
docker build -t is373-review2 .
docker run --rm -p 8000:8000 -v is373-scheduling:/app/data is373-review2
```

To enable model generation in a container, pass the key without copying it into the image:

```powershell
docker run --rm -p 8000:8000 `
  -e OPENAI_API_KEY="$env:OPENAI_API_KEY" `
  -v is373-scheduling:/app/data is373-review2
```

For DigitalOcean, Docker, and Traefik deployment steps, see `DEPLOYMENT.md`.

## Limits and manual validation

- Live OpenAI generation has not been verified; the current local configuration intentionally uses extractive fallback.
- The group coursework case study has limited public evidence; see `REVIEW3.md`.
- No DigitalOcean deployment or hosted application test is claimed.

## GitHub and deployment

The source repository is
[GerardA8/IS373-review2](https://github.com/GerardA8/IS373-review2). `.gitignore`
excludes local environments, SQLite files, and `.env` secrets; `.dockerignore`
excludes local environments, SQLite files, and environment files from the
Docker build context. Deployment has not been performed. For DigitalOcean,
Docker, and Traefik setup, see `DEPLOYMENT.md`; replace the sample hostname and
connect the existing Traefik network before deploying.
