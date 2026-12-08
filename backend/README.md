# VulnScope backend

FastAPI service that scans code, stores results, writes explanations and serves the practice exercises.

## What is inside

```
backend/
├── app/
│   ├── main.py            app setup, CORS, rate limiting, routers
│   ├── config.py          all settings (environment variables)
│   ├── scanner.py         runs the detectors and merges their findings
│   ├── detectors/         Semgrep, Bandit and ESLint wrappers, vendored Semgrep rules, ESLint config
│   ├── explanations/      grouping, classification, prompt, Gemini client, static fallback, redaction
│   ├── ml/                optional ML second opinion (logistic regression + ONNX CodeBERT)
│   ├── routers/           auth, scan, explain, me, practice, teacher
│   ├── exercises.py       the 11 practice exercises and their reference fixes
│   ├── ratelimit.py       in-memory sliding-window rate limits
│   └── models.py          SQLAlchemy models: users, scans, findings, exercise attempts
├── scripts/               evaluation scripts (recall check, exercise check, ablation)
├── tests/                 pytest suite
├── Dockerfile
└── requirements.txt
```

## Run it

From the repository root:

```bash
docker compose up --build
```

The API is at <http://localhost:8000>, with interactive docs at <http://localhost:8000/docs>. Settings are documented in the [root README](../README.md#configuration).

## Test it

```bash
docker compose run --rm backend python -m pytest -q
```

CI also runs `bandit -r backend/app -ll` and fails on medium or high findings, so the platform scans its own code.

## How a scan works

1. `POST /scan` checks the code size, then runs the detectors for the chosen language: Semgrep for both languages, Bandit for Python, ESLint with `eslint-plugin-security` for JavaScript.
2. Findings are grouped so the same problem reported by several tools becomes one issue, then mapped to a vulnerability class, a CWE id and an OWASP Top 10 (2025) category.
3. The scan and its issues are stored for the signed-in user.
4. If `ML_ENABLED=true`, an ML second opinion is added to the response.
5. `POST /explain` explains one issue. It uses Gemini when a key is set and falls back to the built-in static explanations otherwise. A suggested fix is scanned again and marked clean only if the issue no longer appears.

Submitted code is never executed.

## Notes

- Semgrep rules are vendored under `app/detectors/semgrep-rules`, so scans do not need network access to download rules.
- The rate limiter keeps its counters in memory, so it is correct for one backend process only.
- Memory: allow about 1 GB, or 2 GB with ML on (Semgrep peaks near 250 MB, the ONNX model needs about 350 MB).
