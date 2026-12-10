# TalentMatch — AI-Based Resume Matching & Candidate Ranking System

A recruiter-focused web app: paste or upload a Job Description (JD), upload a batch of resumes (PDF/DOCX), and get every candidate **scored 0–100, ranked, and explained** using a hybrid of rule-based skill matching and Sentence-Transformer embeddings.

## Problem statement
Recruiters spend hours reading resumes for each opening. Plain keyword search misses candidates who describe the same skill differently ("sklearn" vs "scikit-learn") and rewards keyword stuffing. This project ranks resumes by combining **exact/synonym skill matching**, **semantic similarity**, **experience** and **qualifications**, and shows *why* each score was given.

## Features
- JD input by paste or PDF/DOCX upload; automatic extraction of required vs preferred skills, years of experience and education; skills are editable before saving
- Drag-and-drop batch upload, file validation (type, size, magic bytes), duplicate detection (SHA-256), per-file status, one bad file never fails the batch
- Parsing of name, email, phone, education, skills, experience (years estimated from date ranges), projects, certifications
- Explainable score with per-component breakdown, matched / partially matched / missing skills, dynamically generated explanation
- Dashboard (KPIs, score distribution chart, top 3), sortable/searchable/filterable/paginated ranking table, CSV export, candidate detail page
- One-click demo using bundled synthetic data

## Tech stack
| Layer | Tools |
|---|---|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS 3, Recharts, Lucide React, React Router, Vitest |
| Backend | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2 (SQLite) |
| AI / NLP | sentence-transformers `all-MiniLM-L6-v2`, scikit-learn (TF-IDF fallback), rule-based skill taxonomy |
| Parsing | PyMuPDF (PDF), python-docx (DOCX) |
| Tests | pytest (22 tests), Vitest (5 tests) |

## Architecture
```
React SPA ──/api──▶ FastAPI routes ──▶ services/
                         │               resume_parser.py   (PDF/DOCX → text → fields)
                         │               skill_extractor.py (taxonomy, required/preferred split)
                         │               matching_engine.py (4 component scores + explanation)
                         │               ranking_service.py (sort + categories)
                         └──▶ SQLAlchemy ──▶ SQLite (jobs, candidates; JSON columns)
```
```
backend/app/{api,models,schemas,services,database,utils}   backend/tests
frontend/src/{components,pages,services,hooks,types,test}
sample_data/{resumes,job_descriptions,generate_samples.py}
```

## Matching algorithm
```
Final = 0.40·Skills + 0.30·Semantic + 0.20·Experience + 0.10·Qualification      (each 0–100)
```
1. **Skills (40%)** – The resume is scanned with a taxonomy of ~45 canonical skills and their aliases (`sklearn → Scikit-learn`, `k8s → Kubernetes`) using word-boundary regex (so `Java` ≠ `JavaScript`). Required skills weigh 75%, preferred 25%. Exact/synonym match = 1.0; a *related* skill (PyTorch for TensorFlow = 0.6) earns partial credit, never full.
2. **Semantic (30%)** – JD and resume text are encoded by `all-MiniLM-L6-v2` into 384-d vectors; **cosine similarity** `cos(a,b) = a·b / (‖a‖‖b‖)` measures closeness of meaning. Raw cosine (≈0.10 unrelated → ≈0.65 very close) is linearly rescaled to 0–100 and clipped.
3. **Experience (20%)** – Date ranges ("Jan 2021 – Present") in the Experience section are parsed, overlapping ranges merged, and totalled. `score = min(years / required, 1) × 100`.
4. **Qualification (10%)** – Highest detected degree vs required level; each level short costs 35 points; certifications add +5.

**Missing information is not zero by default:** unverifiable experience → 35, undetected education → 40, JD without experience requirement → experience not penalised, JD with no recognisable skills → skill score 50.

**Ranking:** sort by final score descending (ties broken by name, so order is deterministic). Rank is global — filtering the table does not change anyone's rank. Categories: ≥70 highly matched, 45–69 needs review, <45 low.

### Why better than keyword counting
Synonyms are normalised, related skills get partial credit, embeddings reward resumes that describe the right work in different words, required vs preferred are separated, and experience/education are compared with actual requirements — and every number can be traced in the breakdown.

### Limitations (also shown in the app)
- Skill detection is dictionary-based; skills outside `SKILL_TAXONOMY` are invisible, and a skill listed ≠ a skill demonstrated.
- JD phrases like "FastAPI, Flask **or** Django" are all treated as required (no OR-logic yet).
- Experience is estimated from date ranges only; role relevance is not weighed; unusual date formats are missed.
- Whole-document embeddings dilute signal for long resumes; MiniLM is English-centric and truncates at ~256 word-pieces, so long resumes are only partly encoded.
- Scanned PDFs are not OCR'd. Heuristics for name/section detection can fail on creative layouts.
- Scores measure JD relevance, **not** hiring probability, and models can encode bias — keep a human in the loop.

## Setup & run
Prerequisites: Python 3.10+, Node 18+.

**Backend**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000               # API docs: http://localhost:8000/docs
```
The first start downloads `all-MiniLM-L6-v2` (~90 MB) from HuggingFace. If it cannot be downloaded, the engine logs a warning and falls back to TF-IDF cosine similarity; `GET /api/health` and every score breakdown report which backend was used (`embedding_backend`). Set `USE_FALLBACK_EMBEDDINGS=1` to force the fallback.

**Frontend**
```bash
cd frontend
npm install
npm run dev        # http://localhost:5173  (proxies /api to :8000)
```

**Demo:** open the app and click **Load sample data** (12 synthetic resumes vs the AI/ML Engineer JD). Regenerate samples with `python sample_data/generate_samples.py`.

**Docker (untested in the build environment):** `docker compose up --build` → http://localhost:8080

## Tests
```bash
cd backend && pytest -q        # 22 tests: parsing (PDF/DOCX/corrupt), skills, scoring bounds, ranking, API, 10-resume batch, duplicates
cd frontend && npm test        # 5 component/unit tests
cd frontend && npm run build   # type-check + production build
```

## API
| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | health + active embedding backend |
| POST | `/api/jobs/extract-skills` | `{text}` → required/preferred skills, years, education |
| POST | `/api/jobs/parse-file` | upload JD PDF/DOCX → text |
| POST | `/api/jobs` | create job (skills auto-extracted unless supplied) |
| GET | `/api/jobs`, `/api/jobs/{id}` | list / get jobs |
| DELETE | `/api/jobs/{id}` | delete job + candidates (cascade) |
| POST | `/api/jobs/{id}/analyze` | multipart `files[]` → parse, score, store; per-file status |
| GET | `/api/jobs/{id}/candidates` | ranked list; query: `q`, `min_score`, `max_score`, `skill` |
| GET | `/api/jobs/{id}/stats` | dashboard KPIs |
| GET | `/api/jobs/{id}/export` | CSV download |
| GET | `/api/candidates/{id}` | full analysis |
| POST | `/api/demo/load?jd=` | load bundled sample JD + resumes |

Errors use proper status codes (400 bad upload, 404 missing, 422 validation).

## Database
`jobs(id, title, description, required_skills JSON, preferred_skills JSON, required_experience, required_education, created_at)` 1—N `candidates(id, job_id FK, name, email, phone, resume_filename, file_hash, extracted_text, skills JSON, education JSON, experience JSON, certifications JSON, projects JSON, matching_score, score_breakdown JSON, matched_skills JSON, missing_skills JSON, explanation, created_at)`; deleting a job cascades.

## Interview cheat-sheet
- **Parsing:** PyMuPDF/python-docx give raw text → split into sections by heading names → regex for email/phone → date-range regex for experience → degree keywords for education.
- **Skill extraction:** taxonomy of canonical skills + aliases, matched with word-boundary regex; JD headings ("Nice to have") decide required vs preferred.
- **Embeddings:** MiniLM turns text into a 384-d vector so similar meanings are close in space.
- **Cosine similarity:** angle between vectors; independent of text length; 1 = same direction.
- **Score:** four 0–100 components combined with fixed weights; breakdown stored with each candidate.
- **Ranking:** descending sort with deterministic tie-break.
- **Honest caveat to volunteer:** weights (40/30/20/10) are a reasoned starting point, not tuned on labelled hiring data.

## Future improvements
OR-logic and skill-level weighting in JDs, chunk-level embeddings, OCR for scans, configurable weights in the UI, labelled-data calibration, authentication, background job queue for large batches, bias/fairness audit.

## Screenshots
_Add screenshots here after running the app locally (Dashboard, Screening, Rankings, Candidate details)._

## GitHub
```bash
git init && git add . && git commit -m "AI resume matching & ranking system"
git branch -M main
git remote add origin https://github.com/<your-username>/resume-matcher.git
git push -u origin main
```
