# NJIT IS373 Review 3 - Checked Release

Application version: **0.2.0** (declared in FastAPI metadata).

This report distinguishes local results, GitHub Actions results, and hosted
application results. It does not treat an HTTP response from a portfolio link
as evidence that this FastAPI application is deployed.

## Portfolio requirements

| Requirement | Result and evidence | Limitation |
|---|---|---|
| Target role and introduction | The portfolio states Web Application Developer, specializing in backend development and relational databases. | None identified. |
| Individual case study | The public ShiftCheck repository links to merged [PR #6](https://github.com/GerardA8/Gerards-app-studio/pull/6), which adds server-side role checks for `/admin` and `GET /api/admin`. The linked [APP-003 record](https://github.com/GerardA8/Gerards-app-studio/blob/main/LEARNING.md#app-003) describes observed member/admin behavior and discloses AI implementation assistance. | The separate ShiftCheck application was not re-tested as part of this release. The evidence link records its own checks; those are not this repository's CI results. |
| Coursework cryptocurrency project | The existing portfolio identifies a cryptocurrency coursework application and links its [public demo](https://ga295-crypto-app.netlify.app/), which returned HTTP 200. | The source repository was not retrievable anonymously (HTTP 404; this does not distinguish private from missing). Implementation details, group attribution, and the learner's individual contribution are not independently verified; the portfolio says so rather than asserting them. |
| Scheduling Database Assistant | The portfolio links to the local RAG interface and this repository's [source code and test evidence](https://github.com/GerardA8/IS373-review2). | Live AI generation remains unfinished and unverified. |
| Employer research | The Authentic New Grad Software Engineer posting was reachable and describes React, Python/FastAPI, data systems, and an on-site New York office requirement; PostgreSQL appears as a nice-to-have. | Checked on December 11, 2026. This is role research, not a claim of eligibility, application, or employment. |
| Contact | The portfolio links to the genuine [GitHub profile](https://github.com/GerardA8); no unverified email address is published. | No separate email/contact form is provided. |
| Navigation, external links, accessibility, keyboard, and mobile | Eight external links returned HTTP 200; all five in-page navigation links resolved; keyboard focus indicators and four viewport widths were checked below. | Manual checks do not constitute a full WCAG audit or assistive-technology certification. |

### Link and browser checks

All eight unique external portfolio links returned HTTP 200:

- [GitHub profile](https://github.com/GerardA8)
- [ShiftCheck repository](https://github.com/GerardA8/Gerards-app-studio)
- [Merged role-protection PR #6](https://github.com/GerardA8/Gerards-app-studio/pull/6)
- [APP-003 learning record](https://github.com/GerardA8/Gerards-app-studio/blob/main/LEARNING.md#app-003)
- [Cryptocurrency demo](https://ga295-crypto-app.netlify.app/)
- [IS373 Review 2 repository](https://github.com/GerardA8/IS373-review2)
- [Authentic job posting](https://job-boards.greenhouse.io/authenticinsurance/jobs/4114318009)
- [Original employer research and plan](https://github.com/GerardA8/Gerards-app-studio/blob/main/individual-review/README.md)

Browser checks on `http://localhost:8000` found all five in-page navigation
links (`Home`, `Projects`, `Career research`, `AI assistant`, and `Contact`)
changed to the expected hash and resolved to one target each. All fragment
links had targets and there were no duplicate element IDs.

Keyboard testing reached the visible “Skip to main content” link first, then
“Home”; both showed a 3px solid focus outline. Basic accessibility checks
confirmed `lang="en"`, a page title, one `main` landmark, a labelled question
input, and a polite live region. The four mobile/tablet widths checked (320,
375, 390, and 768 CSS pixels) had no horizontal overflow.

The browser UI submitted the supported employee-shifts question and displayed
an “Extractive fallback answer” plus the retrieved `query-02` passage and its
`Scheduling schema, Employee shift query` citation. These are manual browser
checks, not a full WCAG audit or assistive-technology certification.

## RAG requirements

| Requirement | Result and evidence | Limitation |
|---|---|---|
| SQLite persistence | A local FastAPI server was stopped and restarted on port 8011 with the same temporary `SCHEDULING_DB`; both runs returned five records with the same stable IDs: `constraints-01`, `dictionary-01`, `query-01`, `query-02`, and `schema-01`. The temporary database and test server were removed afterward. | This verifies local persistence, not backup/restore or production storage. |
| Supported scheduling question | `How do I find all shifts assigned to an employee?` returned `answer_type=extractive-fallback`, source `query-02`, and citation `Scheduling schema, Employee shift query`. The answer joins `Shifts` to `Assignments` and filters by `employee_id` with a parameter. | Sources are course-created fictional schema notes, not a real employer database. |
| Unsupported question | `What is my employer overtime policy?` returned `answer_type=no-evidence`, zero passages, and “Insufficient evidence in the source collection.” | The source collection intentionally covers only its documented scheduling schema. |
| Source import idempotence | The automated import test runs `ingest()` twice and confirms the five stable records remain unique. | Startup imports the bundled `sources.json`; there is no public source-import feature. |
| Unauthorized import or modification | The test suite verifies that `/api/import` is absent (404) and `POST`, `PUT`, `PATCH`, and `DELETE` on `/api/sources` are rejected (405). | Reads from `GET /api/sources` are intentionally public; no mutation route exists to authorize. |
| Citations and answer mode | The supported response returns retrieved passage metadata and its citation. The browser renders the answer type and cited retrieved passage. | Extractive answer prose itself does not append the citation; the retrieved passage carries it. |
| Paid AI usage | The working extractive fallback was verified without a configured API key. Live OpenAI generation remains unfinished and unverified; this release made no live model request. | Mocked API tests do not establish live model access. |

## Release checks

### Local

- Automated suite: `.\.venv\Scripts\python.exe -m pytest -q` returned
  **14 passed, 1 warning in 1.92s** (Starlette deprecation warning for using
  `httpx` with `TestClient`).
- The suite covers fallback and no-evidence behavior, retrieved source IDs and
  metadata, repeated import, real process-restart persistence, read-only source
  routes, rate limiting, health response, and mocked AI success/failures.
- The running local application on `http://localhost:8000` returned HTTP 200
  for `/` and `{"status":"ok"}` for `/api/health`.
- Manual supported and unsupported RAG responses are recorded above.
- Docker validation was unavailable: the Docker CLI is not installed or not on
  `PATH`, so no image build or Compose validation was run.
- Exact run output and additional manual results are in `checks.txt`.

### GitHub Actions CI

`.github/workflows/tests.yml` runs `pytest -q` on pushes and pull requests
targeting `main`, using Python 3.12 and read-only repository permissions.

**Result:** GitHub Actions run [#1](https://github.com/GerardA8/IS373-review2/actions/runs/48844263365)
passed on `main` for commit `73884241c8bf6d1e226f8725b2f2faf9dd972855`.
Its test step reported **14 passed, 1 warning in 1.03s**. The warning is
Starlette's deprecation notice for using `httpx` with `TestClient`.

### Hosted application

No DigitalOcean deployment was performed. No hosted FastAPI/RAG checks were
run. The portfolio's external links were checked separately and are not hosted
application test results.

## Version and setup

Version **0.2.0** is exposed as FastAPI application metadata. For Windows
PowerShell local setup and DigitalOcean deployment preparation, use the
instructions in [README.md](README.md) and [DEPLOYMENT.md](DEPLOYMENT.md).

## Remaining work

- Obtain publicly reviewable source/evidence and learner-confirmed contribution
  details before presenting the coursework cryptocurrency project as a verified
  group case study.
- Perform a full accessibility audit with assistive technology and automated
  WCAG checks if required by the course.
- Live OpenAI generation remains unverified; do not enable paid requests without
  the owner intentionally configuring a key.
- Deploy to DigitalOcean only if/when deployment is requested, then record
  actual hosted results separately.
