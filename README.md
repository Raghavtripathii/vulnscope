<div align="center">

# VulnScope

**Find the vulnerability. Understand why. Learn to fix it.**

A web platform that scans Python and JavaScript code for security problems, explains every finding in plain language with a fix that has been re-scanned, and teaches the fix through hands-on practice.

[![CI](https://github.com/Raghavtripathii/vulnscope/actions/workflows/ci.yml/badge.svg)](https://github.com/Raghavtripathii/vulnscope/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)

[**Live demo**](https://vulnscope-one.vercel.app) · [Run it locally](#run-it-locally) · [How it works](#how-it-works) · [Results](#results-and-honest-limits) · [Documentation](#documentation)

<img src="docs/screenshots/home.jpeg" alt="VulnScope home page" width="900">

</div>

> **About the live demo.** The website is hosted on Vercel. Its analysis backend runs on the team's own machine, so the demo is online only while the team is demonstrating it. If the page shows a connection error, follow [Run it locally](#run-it-locally); it takes about five minutes.

---

## Why this project exists

Static analyzers find known patterns but explain them badly. AI assistants explain well but can invent problems that are not there. A beginner is left with a list of warnings and no idea what to do.

VulnScope puts the two together:

1. **Rule-based detectors decide what is a problem.** Semgrep, Bandit and ESLint produce the findings.
2. **An explanation is written only for a verified finding.** It says how an attacker would use the flaw and shows a safer version.
3. **The suggested fix is scanned again** with the same detectors, and the user is told whether the problem is gone.
4. **Practice exercises** turn each lesson into a task: fix the code, press *Check my fix*, and the detectors judge the answer.

## What you can do

| | |
|---|---|
| **Scan** | Paste Python or JavaScript. Every finding has a severity, line number, CWE id, OWASP Top 10 (2025) category and the tool that found it. The same problem reported by several tools is merged into one issue. |
| **Explain** | *Explain this issue* gives an exploit scenario and a safer version of the code. The fix is re-scanned, and the card says so. If the AI service is unavailable, built-in static explanations are used instead. |
| **Practice** | 11 exercises across SQL injection, cross-site scripting, hardcoded secrets and broken authentication. Your answer is judged by the detectors, and progress is saved to your account. |
| **Dashboard** | Scan history, issues by type, mistakes you keep repeating, and recommended exercises. |
| **Teacher view** | Class-level statistics for accounts listed in `TEACHER_EMAILS`. |
| **ML second opinion** *(experimental)* | A logistic regression model and a CodeBERT model give a probability that the code is vulnerable. It is clearly labelled as a hint; the detectors stay the reliable part. |

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/scan.jpeg" alt="Scan page with the code editor"><br><sub><b>Scan.</b> Paste code, pick the language, press Run scan.</sub></td>
    <td width="50%"><img src="docs/screenshots/practice.jpeg" alt="Practice page with exercise list and editor"><br><sub><b>Practice.</b> Fix the code and let the detectors check it.</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/screenshots/dashboard.jpeg" alt="Dashboard with statistics"><br><sub><b>Dashboard.</b> Your progress and repeated mistakes.</sub></td>
    <td width="50%"><img src="docs/screenshots/login.png" alt="Sign in page"><br><sub><b>Accounts.</b> Cookie-based sign in.</sub></td>
  </tr>
</table>

## How it works

```mermaid
flowchart LR
    U["Browser<br/>Next.js app"] -->|"/api proxy"| API["FastAPI backend"]
    API --> SG["Semgrep<br/>rules vendored in the repo"]
    API --> BD["Bandit<br/>Python"]
    API --> ES["ESLint + security plugin<br/>JavaScript"]
    SG --> M["Merge, classify and map<br/>to CWE and OWASP"]
    BD --> M
    ES --> M
    M --> DB[("PostgreSQL")]
    API -.->|"optional"| ML["ML second opinion<br/>TF-IDF + LR and CodeBERT (ONNX int8)"]
    M --> EX["Explain: Gemini, or built-in static text"]
    EX --> RS["Re-scan the suggested fix"]
```

Design decisions that matter:

- **Static analysis only.** Submitted code is parsed and scanned, never executed. This is a deliberate part of the scope.
- **Grounded explanations.** The AI only sees findings the detectors have already confirmed.
- **Verified fixes.** A suggested fix that still triggers the same finding is not shown as a verified fix.
- **Privacy before the AI call.** Long token-like strings are redacted from the code before anything is sent to the explanation service.
- **Defensive backend.** Passwords are hashed with bcrypt, sessions use an `httpOnly` cookie, requests are rate limited per user or IP, code size and detector run time are capped, and the backend scans itself with Bandit in CI.
- **Honest ML.** The ML models are an experiment, shown as one, and never replace the detector results.

## Results and honest limits

Every number below comes from a script and report in this repository. The limits are as important as the results.

| Question | Result | Where to look |
|---|---|---|
| Do the detectors find known flaws in real vulnerable apps? | **19 of 28** hand-labelled flaws found (68%, 95% CI 49 to 82%) in NodeGoat, Vulnerable-Flask-App and pygoat, matching the right class on the exact line. For the three core classes it was **19 of 21** (90%). Hardcoded secrets: 15 of 16. SQL injection: 2 of 2. XSS: 1 of 2. **Broken authentication is the weak spot: 1 of 8.** | [`docs/eval`](docs/eval) |
| Can an ML model learn to find vulnerabilities in real code? | **Not reliably.** On the cleaned CVEfixes test set (3,114 functions) every approach is close to chance: ROC-AUC 0.559 for CodeBERT, 0.545 for TF-IDF + logistic regression, 0.534 for random forest, 0.501 for a function-length baseline. CodeBERT beats the length baseline significantly, but not the logistic regression. | [`docs/phase2-decisions.md`](docs/phase2-decisions.md), [`ml/results`](ml/results) |
| What does the deployed ML second opinion rest on? | A synthetic set of template-generated snippets. It is perfect on its own random split, which says little. On a held-out split, soft-vote accuracy is 0.81 (ROC-AUC 0.96). On 64 hand-written snippets, rules alone score 84.4% accuracy (precision 0.92, recall 0.75) and the hybrid 82.8% (precision 0.80, recall 0.88). The ML raises recall and costs precision. **It does not beat the rules on accuracy**, which is why it is labelled experimental. | [`ml/results/easy`](ml/results/easy) |
| Does grounding the AI in detector findings give better fixes? | **Not measurably.** On 31 snippets a good fix was produced 83% of the time with grounding and 84% without (paired exact test p = 1.0). The benefit of the design is the re-scan check and the audit trail, not a higher fix rate. | [`docs/ablation`](docs/ablation) |

Limits you should know about:

- Detection is only as good as the rules. Broken authentication needs data flow and design knowledge that pattern rules mostly lack.
- The CVEfixes benchmark compares code before and after a fix. The two versions are usually near-identical, which makes the problem very hard and the scores low for every method.
- The recall check uses 28 hand-made labels from 3 apps. It is a sanity check, not a benchmark.
- "Fix verified" means the detectors no longer flag the problem. It does not prove the code is secure.
- Rate limiting is in memory and correct for a single backend process only.
- A classroom pilot study was run with students; the materials are in [`docs/pilot`](docs/pilot). Individual responses are private and are not in this repository.

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 16, React 19, TypeScript, Tailwind CSS 4, Monaco editor, Vitest and Testing Library |
| Backend | Python 3.12, FastAPI, SQLAlchemy 2, PostgreSQL 16, bcrypt, PyJWT |
| Detectors | Semgrep (vendored `security-audit`, `owasp-top-ten` and `secrets` rulesets plus custom rules), Bandit, ESLint with `eslint-plugin-security` |
| ML | scikit-learn (TF-IDF + logistic regression), CodeBERT fine-tuned and exported to ONNX int8, ONNX Runtime |
| Explanations | Google Gemini API with a built-in static fallback |
| Delivery | Docker Compose, GitHub Actions (backend tests, Bandit self-scan, frontend lint, type check and tests), k6 load test |

## Run it locally

You need **Git**, **Docker Desktop** and **Node.js 20 or newer**.

**1. Get the code**

```bash
git clone https://github.com/Raghavtripathii/vulnscope.git
cd vulnscope
```

**2. Configure the backend.** Create the file `backend/.env`:

```dotenv
DATABASE_URL=postgresql+psycopg://vulnscope:vulnscope@localhost:5432/vulnscope
JWT_SECRET_KEY=any-long-random-text
GEMINI_API_KEY=
TEACHER_EMAILS=
```

`GEMINI_API_KEY` is optional. Without it, *Explain this issue* uses the built-in static explanations. You can get a free key at <https://aistudio.google.com/apikey>.

**3. Start the backend and the database**

```bash
docker compose up --build
```

The API is now at <http://localhost:8000> (check <http://localhost:8000/health>).

**4. Start the frontend** in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:3000>, create an account and scan something.

**Optional: turn on the ML second opinion.** The model files are too large for git except the small logistic regression one. Put these three files in a folder:

```
lr_model.json
onnx/codebert_int8.onnx
codebert_tokenizer/tokenizer.json
```

Then set `ML_ENABLED=true` and `VULNSCOPE_MODELS_DIR=<that folder>` in a root-level `.env` file and run `docker compose up -d --force-recreate backend`. See [`ml/README.md`](ml/README.md) for how the models are produced.

## Configuration

All settings are environment variables read by `backend/app/config.py`.

| Variable | Default | Meaning |
|---|---|---|
| `ENVIRONMENT` | `development` | Set to `production` to require a strong `JWT_SECRET_KEY` (32 bytes or more). |
| `DATABASE_URL` | local PostgreSQL | SQLAlchemy URL, `postgresql+psycopg://...` |
| `JWT_SECRET_KEY` | random per start in development | Signs login cookies. **Always set it in production.** |
| `JWT_EXPIRE_MINUTES` | `10080` (7 days) | Login lifetime. |
| `GEMINI_API_KEY` / `GEMINI_MODEL` | empty / `gemini-3.5-flash-lite` | Explanation service. Empty means static explanations only. |
| `TEACHER_EMAILS` | empty | Comma-separated emails that get the Teacher page. |
| `CORS_ORIGINS` | `http://localhost:3000` | Comma-separated allowed origins. |
| `COOKIE_SECURE` | `false` | Set `true` when served over HTTPS. |
| `RATE_LIMIT_ENABLED` | `true` | Per user or IP limits, for example 15 scans and 8 explanations per minute. |
| `TRUST_FORWARDED_FOR` | `false` | Set `true` only behind a proxy you trust, so limits use the real client IP. |
| `ML_ENABLED` / `ML_MODELS_DIR` | `false` / `/models` | ML second opinion and where its files live. |
| `MAX_CODE_SIZE_BYTES` | `200000` | Largest scan accepted. |
| `SEMGREP_TIMEOUT_SECONDS`, `BANDIT_TIMEOUT_SECONDS`, `ESLINT_TIMEOUT_SECONDS` | `30`, `15`, `30` | Per-detector time limits. |

Frontend: `NEXT_PUBLIC_API_URL` (default `http://localhost:8000`) is where the browser sends API calls. `BACKEND_URL` is used only at build time to forward `/api/*` to the backend (see below).

## API overview

Interactive docs are served at `/docs` on the running backend.

| Method and path | Purpose |
|---|---|
| `GET /health` | Liveness check |
| `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`, `GET /auth/me` | Accounts and session |
| `POST /scan` | Scan code and store the result (`language`, `code`) |
| `GET /scans/{id}/issues` | Issues of one scan |
| `POST /explain` | Explanation and verified fix for one issue |
| `GET /me/stats`, `GET /me/scans`, `GET /me/progress` | Dashboard data |
| `GET /exercises`, `GET /exercises/{id}`, `POST /exercises/{id}/attempt` | Practice |
| `GET /teacher/stats` | Class overview (teacher accounts only) |

## Deploying

The live demo uses **Vercel** for the website and a **self-hosted backend** (Docker Compose behind a secure tunnel).

**Frontend on Vercel**

1. Import the repository and set the **Root Directory** to `frontend`.
2. Add `BACKEND_URL` = your backend's public HTTPS address (no trailing slash) and `NEXT_PUBLIC_API_URL` = `/api`.

Next.js then forwards `/api/*` to the backend, so the browser only talks to one domain. This matters: the login cookie is `SameSite=Lax`, and a browser will not send it from one site to another.

**Backend**

Set at least: `ENVIRONMENT=production`, a long `JWT_SECRET_KEY`, `COOKIE_SECURE=true`, `TRUST_FORWARDED_FOR=true`, `CORS_ORIGINS=<your site>`, `DATABASE_URL`. Do not leave the example secrets from this README in place.

**Memory.** Measured on one scan: Semgrep peaks at about 250 MB and the ONNX CodeBERT model needs about 350 MB once loaded (126 MB on disk). Plan for **at least 1 GB, ideally 2 GB**, with ML on. The 512 MB free tiers of most hosts are too small.

## Testing

```bash
# Backend (inside Docker, same as CI)
docker compose run --rm backend python -m pytest -q

# Frontend
cd frontend
npm run lint
npx tsc --noEmit
npm test
```

There are over 200 automated tests. GitHub Actions runs the backend tests, a Bandit scan of the backend's own code (it fails on medium or high findings) and the frontend checks on every pull request.

## Repository layout

```
vulnscope/
├── backend/      FastAPI app: detectors, explanations, ML scoring, auth, rate limiting, tests
├── frontend/     Next.js app: scanner, practice, dashboards, tests
├── ml/           dataset building, baselines, CodeBERT fine-tuning, ONNX export, evaluation
├── docs/         scope, decisions, evaluation reports, ablation, pilot materials, literature
├── loadtest/     k6 load test and results
├── deploy/       deployment helper files
└── docker-compose.yml
```

## Documentation

- [`docs/scope.md`](docs/scope.md): what is in and out of scope, and why
- [`docs/phase2-decisions.md`](docs/phase2-decisions.md): dataset cleaning, decisions and findings
- [`docs/eval`](docs/eval): recall on public vulnerable apps
- [`docs/ablation`](docs/ablation): grounded versus free-form explanations
- [`docs/literature/related-work.md`](docs/literature/related-work.md): related work
- [`docs/pilot`](docs/pilot): classroom pilot materials
- [`backend/README.md`](backend/README.md), [`ml/README.md`](ml/README.md), [`frontend/README.md`](frontend/README.md)

## Roadmap

- Password reset and email verification
- Better broken-authentication rules (the weakest class in the recall check)
- Always-on hosting for the backend
- Line-level highlighting from the ML model
- More languages beyond Python and JavaScript

## Academic context

**Automated Source Code Vulnerability Assessment and Pedagogical Feedback Platform Using Hybrid Static Analysis and Fine-Tuned Transformer Models**

BCA minor project (BCA3092), School of Computer Application and Technology, Galgotias University, 2026-27.
Guide: Mr. Rama Shankar Yadav. A research manuscript in IEEE conference format is in preparation.

**Team**

| Name | Focus |
|---|---|
| Raghvendra Tripathi | Dataset, classical ML and CodeBERT fine-tuning, evaluation |
| Ayush Mishra | Frontend, pedagogical layer, dashboards |
| Deepanshu Rishi | Backend, orchestration, deployment, CI/CD |

**References**

- Zou et al. (2025). Code vulnerability detection based on augmented program dependency graph and optimized CodeBERT. *Scientific Reports* 15:39301. <https://www.nature.com/articles/s41598-025-23029-4>
- Fu and Tantithamthavorn (2022). LineVul: A Transformer-based Line-Level Vulnerability Prediction. *MSR 2022*.
- Feng et al. (2020). CodeBERT: A Pre-Trained Model for Programming and Natural Languages. *EMNLP Findings 2020*.

## Acknowledgements

Built on [Semgrep](https://semgrep.dev), [Bandit](https://bandit.readthedocs.io), [ESLint](https://eslint.org) with [eslint-plugin-security](https://github.com/eslint-community/eslint-plugin-security), the [CVEfixes](https://github.com/secureIT-project/CVEfixes) dataset, and the intentionally vulnerable apps [NodeGoat](https://github.com/OWASP/NodeGoat), [Vulnerable-Flask-App](https://github.com/anxolerd/dvpwa) and [pygoat](https://github.com/adeyosemanputra/pygoat) used for the recall check.

## License

MIT. See [LICENSE](LICENSE).
