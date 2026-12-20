<img width="1525" height="1031" alt="Monochrome Developer Fault Analysis Dashboard" src="https://github.com/user-attachments/assets/96cfa088-d239-44ca-9581-127b710fc6db" /># LOCVEX — AI-Powered Fault Localization Engine

**Detect the bug. Trace the cause. Pinpoint the fix.**

LOCVEX is a lightweight, local-first fault localization prototype. It analyzes Python source code, reports suspicious locations with line numbers, explains the evidence, and suggests a next step.

> **Current scope:** v0.1.0 is a heuristic static-analysis prototype, not a trained AI model. A finding is a lead for developer review, not proof that a line is the root cause. It currently supports Python only.


  ## LOCVEX Dashboard

![LOCVEX Dark Frontend Dashboard](Monochrome Developer Fault Analysis Dashboard.png)
)


The interface uses a minimal black/dark theme with violet accents. No green status indicators are used.

## Features in v0.1.0

- Paste Python source code into a simple browser interface.
- Add an optional issue description and expected behavior.
- Detect selected suspicious patterns using Python's AST and lightweight source checks.
- Show the line number, severity, evidence, recommendation, and heuristic confidence.
- Run locally; source code is not sent to a third-party API.
- FastAPI JSON endpoint for programmatic use.

## Tech stack

- Python 3.10+
- FastAPI + Uvicorn
- Pydantic
- Vanilla HTML, CSS, and JavaScript
- Pytest

## Quick start (macOS / Linux)

### 1. Download and extract

Extract the ZIP file, then open Terminal and move into the project folder:

```bash
cd AI-Powered-Fault-Localization-Engine
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Start the frontend and backend

```bash
uvicorn app.main:app --reload
```

### 5. Open LOCVEX in your browser

Visit:

```text
http://127.0.0.1:8000
```

Keep the Terminal window running while using the frontend. To stop the server, press `Control + C`.

## Frontend: step-by-step usage

1. **Open the dashboard** at `http://127.0.0.1:8000`.
2. **Add source code** by pasting a Python function or file into the Source code editor.
3. **Or load the example** by clicking `Load example`. This fills the editor with a small sample containing patterns the prototype can flag.
4. **Select the language.** Version 0.1.0 currently supports Python.
5. **Describe the issue (optional).** Explain what is going wrong, such as an incorrect result or an exception.
6. **Describe expected behavior (optional).** State what the code should do instead.
7. **Click Analyze source.** LOCVEX sends the code to its local FastAPI backend running on your machine.
8. **Review Analysis results.** Each finding includes a line number, severity, evidence, recommendation, and heuristic confidence.
9. **Verify the result yourself.** Run tests and inspect the surrounding code before changing anything. A clean result does not mean the program is bug-free.

## API usage

The frontend calls `POST /api/analyze`. You can also call it directly:

```bash
curl -X POST http://127.0.0.1:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "language": "python",
    "issue": "Average fails for an empty list",
    "expected_behavior": "Return a clear validation error",
    "code": "def average(values):\\n    return sum(values) / len(values)"
  }'
```

Health check:

```text
GET http://127.0.0.1:8000/api/health
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## Run tests

```bash
pytest -q
```

## Project structure

```text
AI-Powered-Fault-Localization-Engine/
├── app/
│   ├── main.py
│   └── static/
│       ├── index.html
│       ├── styles.css
│       └── app.js
├── examples/
│   └── buggy_sample.py
├── screenshots/
│   └── locvex-dashboard.png
├── tests/
│   └── test_analyzer.py
├── .gitignore
├── LICENSE
├── README.md
├── pyproject.toml
└── requirements.txt
```

## Current analysis checks

- Python syntax errors
- `eval()` usage
- Bare `except` clauses
- Empty function bodies containing only `pass`
- Potential debug `print()` calls
- TODO/FIXME markers

These checks are intentionally limited and may produce false positives or miss real defects.

## Roadmap

- [ ] Add test-result and stack-trace ingestion.
- [ ] Add coverage-guided suspiciousness ranking.
- [ ] Add richer control-flow and data-flow analysis.
- [ ] Add repository-level analysis.
- [ ] Add optional LLM-based explanation with explicit user configuration.
- [ ] Add more language adapters.
- [ ] Improve evaluation using public fault-localization benchmarks.

## Privacy and security

LOCVEX v0.1.0 processes submitted source code through the local application process. Do not expose the development server to an untrusted network. Review code before running it; LOCVEX analyzes source and does not execute the submitted program.

## License

MIT
