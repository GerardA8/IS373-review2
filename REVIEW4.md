# IS373 Review 4 - Improve

## Review method

This was an **AI-assisted simulated usability review**, not actual classmate
feedback. No classmate or other human participant was asked to use the site.
The walkthrough considered two likely tasks: finding the target role and
evidence for technical skills, and checking what sources support a RAG answer
or why the assistant could not answer.

The portfolio and RAG interface were checked locally at
`http://127.0.0.1:8000/`. The same supported and unsupported questions were
submitted before and after the RAG change. No paid API key or live model call
was used.

## Portfolio: make career skills and evidence discoverable

### Usability issue found

Before the change, the target role appeared in the introduction and career
research text, but there was no dedicated skills-and-evidence section or
navigation link to one. A visitor had to infer skills from project descriptions
and find code evidence within separate project links. A featured coursework
project without established IS373 evidence was also present.

### Improvement and reason

- Added a `Career & skills` navigation link and an explicit target-career
  heading and statement.
- Added four concise skill groups, each linked to the relevant IS373 code,
  source records, or automated tests.
- Removed the featured project that had no established IS373 evidence.
- Added an explicitly unfinished IS373 group-project case-study card rather
  than inventing project details or attribution.

This gives visitors a direct path from the target role to project evidence and
keeps featured case studies within the available IS373 evidence.

### Before-and-after test

The original browser check inspected navigation, career/skill headings, and
project evidence links.

| Result | Before | After |
|---|---|---|
| Direct career/skills navigation | No such link; navigation contained Home, Projects, Career research, AI assistant, Contact, and GitHub. | `Career & skills` is present and navigates to `#skills`, which resolves to one section. |
| Dedicated technical skills and evidence | No “Technical skills & evidence” section was found. | One section lists backend, relational data, web-interface, and testing skills with four direct evidence links. |
| Target role visibility | The role appeared as “Web Application Developer” in the hero and within career-research text. | The hero labels it “Target career: Web Application Developer”; the skills section repeats the specialization. |
| Project case-study scope | A coursework project without established IS373 evidence was featured. | Featured entries are the ShiftCheck individual case study, the IS373 group case study marked unfinished, and this RAG project. |

After the change, the browser confirmed that the `Career & skills` link changed
the URL fragment to `#skills` and the target count was one. Four evidence links
were visible: API/SQLite implementation, source records, portfolio/RAG UI, and
automated tests.

## RAG: clarify citations and missing evidence

### Usability issue found

For the supported question, the source citation was embedded in a long
paragraph with the source ID, heading, and passage. The interface had no
separate citation label. For the unsupported question, it displayed an empty
“Retrieved passages” heading after the insufficient-evidence message, without
explaining what topics were covered.

### Improvement and reason

- Render each source as a separate card with its heading, an explicit citation,
  source ID/version, and passage text.
- Change the answer panel heading to “Sources used” when passages were
  retrieved.
- When no evidence was found, display “No supporting sources found” and
  concise guidance pointing to topics covered by the stored notes.

This separates the citation from the excerpt and makes the no-evidence outcome
understandable without suggesting that empty passages support the answer.

### Before-and-after test

Both questions were submitted through the browser UI before and after the
change. The app ran without `OPENAI_API_KEY`; these were extractive/no-evidence
results, not AI-generated answers.

**Supported question:** “How do I find all shifts assigned to an employee?”

| Result | Before | After |
|---|---|---|
| Answer type and result | Extractive fallback returned the expected SQL joining `Shifts` to `Assignments` and filtering by `employee_id`. | Same extractive fallback answer and SQL. |
| Source display | The panel said “Retrieved passages”; the citation was embedded in the passage paragraph. The browser found zero distinct citation elements. | The panel says “Sources used”; one source card displays the separate citation `Fictional Employee Scheduling Schema Reference - Scheduling schema, Employee shift query`, source ID `query-02` (version 1), and the passage. |

**Unsupported question:** “What is my employer overtime policy?”

| Result | Before | After |
|---|---|---|
| Evidence result | “No-evidence response: Insufficient evidence in the source collection.” followed by an empty “Retrieved passages” heading. | The same no-evidence answer, followed by “No supporting sources found” and guidance to ask about employee/shift assignments, table relationships, or assignment fields. |
| Retrieved sources | Zero. | Zero; the interface does not display a source card or imply evidence exists. |

## Case-study evidence and limits

- **Individual case study:** [ShiftCheck](https://github.com/GerardA8/Gerards-app-studio)
  has linked implementation and learning evidence in the portfolio, including
  [merged PR #6](https://github.com/GerardA8/Gerards-app-studio/pull/6). This
  report does not claim that the separate application was retested here.
- **IS373 RAG project:** source, database, interface, and test evidence link
  directly to this [repository](https://github.com/GerardA8/IS373-review2).
- **IS373 group case study:** **unfinished**. The available material in this
  repository does not establish a verifiable IS373 group project, the learner's
  contribution, and supporting evidence links together. No project details or
  attribution have been inferred. Add the case study only after sufficient
  IS373-specific evidence is available.

## Automated tests and limitations

`.\.venv\Scripts\python.exe -m pytest -q` returned **14 passed, 1 warning in
2.51s**. The warning is Starlette's deprecation notice about using `httpx` with
`TestClient`. The automated suite exercises the FastAPI/RAG behavior; the
before-and-after interface observations above were manual browser checks.

GitHub Actions [run #3](https://github.com/GerardA8/IS373-review2/actions/runs/48847236933)
passed on the usability-improvement commit `8278c61b0a4dedcf79ed6deebe315e9130f433f3`.
The workflow test step reported **14 passed, 1 warning in 1.39s**; the warning
is the same Starlette/httpx `TestClient` deprecation notice.

No human peer feedback, formal accessibility audit, live AI generation, or
deployment was performed for this improvement stage. The source collection is
fictional course material. The group case study remains unfinished.
