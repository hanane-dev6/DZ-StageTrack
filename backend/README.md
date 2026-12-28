# DZ-StageTrack — Backend API (FastAPI + PostgreSQL)

Complete, production-oriented REST API backend for **DZ-StageTrack**, an Algerian internship and final-year project (PFE) management platform connecting university students and recruiting companies.

---

## 1. Architecture & Layer Separation

```text
backend/
├── app/
│   ├── main.py                      # FastAPI entrypoint, CORS, security headers, /health, /docs
│   ├── core/
│   │   ├── config.py                # pydantic-settings config, DB URL normalization (Neon/Supabase/Render)
│   │   ├── database.py              # SQLAlchemy 2.0 engine, DeclarativeBase, session dependency
│   │   ├── security.py              # Argon2id password hashing, JWT access/refresh tokens
│   │   ├── dependencies.py          # Bearer JWT auth & RBAC dependencies (STUDENT / COMPANY)
│   │   ├── exceptions.py            # Typed domain exceptions & centralized JSON error handlers
│   │   └── rate_limit.py            # Sliding-window rate limiting on auth & GitHub sync endpoints
│   ├── models/                      # SQLAlchemy 2.0 ORM entities (uml2.svg + CV entities)
│   │   ├── associations.py          # student_skills, offer_skills, offer_universities
│   │   ├── user.py
│   │   ├── student.py
│   │   ├── company.py
│   │   ├── university.py
│   │   ├── speciality.py
│   │   ├── skill.py
│   │   ├── offer.py
│   │   ├── application.py           # Application + ApplicationStatusHistory
│   │   ├── github_cache.py          # 24h cache (uml5.svg)
│   │   ├── project.py               # StudentProject
│   │   └── experience.py            # StudentExperience
│   ├── schemas/                     # Pydantic v2 request/response contracts
│   ├── services/                    # Pure business logic (matching, eligibility, GitHub, CV, etc.)
│   │   ├── auth_service.py
│   │   ├── student_service.py
│   │   ├── company_service.py
│   │   ├── cv_service.py
│   │   ├── offer_service.py
│   │   ├── matching_service.py      # Normalized skill intersection engine (uml6.svg)
│   │   ├── eligibility_service.py   # Independent university eligibility rules (uml6.svg)
│   │   ├── application_service.py   # Lifecycle & strict state machine (uml3.svg)
│   │   ├── github_service.py        # 24h cache + GitHub REST API + stale fallback (uml5.svg)
│   │   └── dashboard_service.py     # Real PostgreSQL-backed aggregations
│   ├── api/v1/                      # REST API routers (/api/v1/*)
│   ├── db/seed.py                   # Idempotent seed for Algerian universities, specialities & skills
│   └── utils/                       # Domain enums, normalization helpers, 58 Algerian wilayas
├── alembic/                         # Alembic migration environment & initial schema (0001_initial_schema)
├── tests/                           # Comprehensive Pytest suite (23 tests)
├── requirements.txt
├── pytest.ini
├── alembic.ini
├── Dockerfile
└── .env.example
```

---

## 2. Technology Stack

- **Python 3.12+**
- **FastAPI** + **Uvicorn**
- **SQLAlchemy 2.0**
- **Pydantic v2** + **pydantic-settings**
- **Alembic** database migrations
- **PostgreSQL** (`psycopg[binary]` 3.x — Render / Neon / Supabase compatible)
- **PyJWT** (access + refresh tokens with `typ` validation)
- **argon2-cffi** (Argon2id password hashing)
- **httpx** (GitHub REST API client with timeouts)
- **Pytest** (isolated automated test suite)

---

## 3. Prerequisites

- Python `3.12+`
- PostgreSQL `14+` (or a Neon / Supabase PostgreSQL connection string)

---

## 4. Installation & Local Setup

### Create virtual environment & install dependencies

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On Linux / macOS:

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Environment Configuration

Copy `.env.example` to `.env` and fill in your values:

```powershell
Copy-Item .env.example .env
```

Generate a strong JWT secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

#### Environment Variables Reference

| Variable | Description | Example |
|---|---|---|
| `APP_NAME` | API title shown in OpenAPI docs | `DZ-StageTrack API` |
| `ENVIRONMENT` | `development`, `test`, or `production` (enforces strong secret & no wildcard CORS in `production`) | `development` |
| `API_V1_PREFIX` | Base prefix for all REST endpoints | `/api/v1` |
| `DATABASE_URL` | PostgreSQL URL (`postgres://` and `postgresql://` are normalized automatically to `postgresql+psycopg://`) | `postgresql+psycopg://postgres:PASS@localhost:5432/dz_stagetrack` |
| `JWT_SECRET_KEY` | Signing secret for JWT access & refresh tokens (min 32 chars in production) | *(random string)* |
| `JWT_ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token TTL | `30` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token TTL | `7` |
| `CORS_ORIGINS` | Comma-separated or JSON list of allowed frontend origins | `http://localhost:5173,https://your-app.vercel.app` |
| `GITHUB_API_TOKEN` | Optional personal token to raise GitHub rate limits | *(empty or token)* |
| `GITHUB_TIMEOUT_SECONDS` | HTTP timeout for GitHub API requests | `8.0` |
| `GITHUB_CACHE_TTL_HOURS` | Local cache freshness window (`uml5.svg`: 24h) | `24` |
| `RATE_LIMIT_ENABLED` | Enable in-memory rate limiting on auth/GitHub routes | `true` |
| `RATE_LIMIT_AUTH_PER_MINUTE` | Max auth calls per IP per minute | `20` |
| `RATE_LIMIT_GITHUB_PER_MINUTE` | Max GitHub sync calls per IP per minute | `10` |
| `CV_MIN_BIO_LENGTH` | Minimum characters required for CV biography completeness | `10` |

### PostgreSQL Setup & Migrations

Create the database:

```sql
CREATE DATABASE dz_stagetrack;
```

Run Alembic migrations:

```bash
alembic upgrade head
```

Seed Algerian reference data (21 universities, 15 specialities, 58+ normalized tech skills — idempotent):

```bash
python -m app.db.seed
```

### Start the Development Server

```bash
uvicorn app.main:app --reload --port 8000
```

Interactive documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health check: `http://localhost:8000/health`

---

## 5. Running Automated Tests

Tests run against an isolated in-memory database (with foreign keys enabled) and verify the full Alembic `upgrade head → downgrade base → upgrade head` cycle.

```bash
pytest -v
```

### Postman Collection (Ready-to-Run)

Two ready-to-import Postman files are included in `backend/postman/`:
- `DZ-StageTrack.postman_collection.json` (61 requests across 8 folders with automatic JWT saving, dynamic `run_id`, and UML3/UML6 assertions)
- `DZ-StageTrack.postman_environment.json` (`baseUrl = http://127.0.0.1:8001`)

To run locally:
1. Open **Postman Desktop** (not the Web Cloud Agent, which blocks `127.0.0.1`).
2. Click **Import** and select both files inside `backend/postman/`.
3. Select the **`DZ-StageTrack Local (8001)`** environment (or change `baseUrl` to `http://127.0.0.1:8000` if started via `start_test.bat`).
4. Run the collection via **Collection Runner** (uncheck folder `08 - Optional Live GitHub Sync` for offline runs).

The exported OpenAPI schema is also available at `backend/openapi.json`.

---

## 6. Key Business Rules & UML Alignment

### Application State Machine (`uml3.svg`)
Strict allowed transitions (only the company owning the offer may transition):

```text
RECUE → EN_ETUDE → ENTRETIEN → ACCEPTEE (terminal)
                             → REFUSEE  (terminal)
```

> **Note:** Per `uml3.svg`, transitioning directly from `EN_ETUDE` to `REFUSEE` is **explicitly forbidden** and returns `409 Conflict` (`INVALID_STATUS_TRANSITION`).
>
> **UI/UX PDF Note:** Pages 19 & 22 of the UI/UX PDF show the label `En attente` on modal/badge mockups, whereas `uml3.svg` and pages 7, 8, 10, 11, 16, 17 strictly specify `RECUE` (`Reçue`). The backend strictly stores `RECUE` and returns `status_label` (`"Reçue"`, `"En étude"`, `"Entretien"`, `"Acceptée"`, `"Refusée"`) plus `allowed_next_statuses` for clean frontend rendering.

### Matching Score & University Eligibility (`uml6.svg`)
- **Independent rules:** Eligibility does **not** alter the matching score, and a 100% score does **not** bypass eligibility.
- **Eligibility:** Empty `authorized_universities` = open to all. Restricted offer = student's `university_id` must match, else application is rejected with `403 Forbidden` (`UNIVERSITY_NOT_ELIGIBLE`).
- **Matching formula:**
  ```text
  score = round((common_normalized_skills / total_required_skills) * 100, 2)
  ```
  Offers with 0 required skills safely return `score: 0.0` (no division by zero).

### GitHub Synchronization & 24h Cache (`uml5.svg`)
- Both `POST /api/v1/github/sync` and `PATCH /api/v1/students/me` (when `github_username` is supplied) use the 24-hour `github_cache` table.
- Fresh cache (< 24h) returns immediately without calling GitHub.
- Expired or missing cache calls GitHub public REST API (`/users/{username}`, `/users/{username}/repos`, and best-effort `/languages`).
- On 404, rate limit, timeout, or outage, stale cached data is returned when available. Profile updates via `PATCH /students/me` are **never blocked** by GitHub downtime.

---

## 7. REST API Endpoints Overview (Frontend Integration Contract)

All endpoints are prefixed with `/api/v1` (except `/`, `/health`, `/docs`, `/redoc`). Send JWT as:
`Authorization: Bearer <access_token>`

### Authentication (`/api/v1/auth`)
- `POST /api/v1/auth/register/student` — Register student & return tokens
- `POST /api/v1/auth/register/company` — Register company & return tokens
- `POST /api/v1/auth/login` — Login & return tokens
- `POST /api/v1/auth/refresh` — Refresh token pair
- `GET  /api/v1/auth/me` — Current user summary, `profile_id`, `display_name`, `initials`

### Reference Data
- `GET  /api/v1/universities?wilaya=&q=` — Algerian universities
- `GET  /api/v1/specialities` — Academic specialities
- `GET  /api/v1/wilayas` — All 58 Algerian wilayas
- `GET  /api/v1/study-levels` — Supported study levels (`L1..M2`, `1CP..3CS`, `Doctorat`)
- `GET  /api/v1/skills` — All normalized skills
- `GET  /api/v1/skills/search?q=python` — Search skills
- `POST /api/v1/skills` — Create normalized skill (auth required, idempotent)

### Student Profile & CV (`/api/v1/students`)
- `GET    /api/v1/students/me` — Student profile + CV completeness + cached GitHub status
- `PATCH  /api/v1/students/me` — Update profile (+ non-blocking GitHub sync)
- `GET    /api/v1/students/me/dashboard` — Real DB dashboard stats & recommendations
- `GET    /api/v1/students/{student_id}/public-profile` — Owner or company with application
- `GET    /api/v1/students/me/cv` — Full structured CV
- `PUT    /api/v1/students/me/cv` — Update full structured CV
- `POST   /api/v1/students/me/projects` | `PATCH .../projects/{id}` | `DELETE .../projects/{id}`
- `POST   /api/v1/students/me/experiences` | `PATCH .../experiences/{id}` | `DELETE .../experiences/{id}`
- `POST   /api/v1/students/me/skills` | `DELETE .../skills/{skill_id}`

### GitHub Integration (`/api/v1/github`)
- `POST /api/v1/github/sync` — Synchronize public profile (24h cache + stale fallback)
- `GET  /api/v1/github/status` — Read local cache status

### Companies (`/api/v1/companies`)
- `GET   /api/v1/companies/me` — Company profile
- `PATCH /api/v1/companies/me` — Update company profile
- `GET   /api/v1/companies/me/dashboard` — Real DB company dashboard
- `GET   /api/v1/companies/{company_id}/public-profile` — Public company info

### Offers (`/api/v1/offers`)
- `POST   /api/v1/offers` — Create offer (`DRAFT` / `PUBLISHED`) (company only)
- `GET    /api/v1/offers?q=&wilaya=&type_stage=&skill_ids=&eligible_only=&sort_by=&page=&page_size=` — Public search (`sort_by`: `recent`, `score_desc`, `eligible_first`, `deadline_asc`)
- `GET    /api/v1/companies/me/offers` — Company's own offers
- `GET    /api/v1/offers/{offer_id}` — Offer details (+ matching & eligibility for students)
- `PATCH  /api/v1/offers/{offer_id}` — Edit own offer
- `PATCH  /api/v1/offers/{offer_id}/close` — Close own offer
- `DELETE /api/v1/offers/{offer_id}` — Delete own offer
- `GET    /api/v1/offers/{offer_id}/eligibility` — Independent university eligibility check

### Applications
- `POST  /api/v1/offers/{offer_id}/apply` — Submit application (student only)
- `GET   /api/v1/students/me/applications?q=&statut=` — Student's applications
- `GET   /api/v1/students/me/applications/{application_id}` — Single application + history
- `GET   /api/v1/companies/me/applications?offer_id=&statut=&sort_by=` — Received applications
- `GET   /api/v1/companies/me/offers/{offer_id}/applications` — Applications for one offer
- `GET   /api/v1/companies/me/applications/{application_id}` — Applicant CV + matching + history
- `PATCH /api/v1/companies/me/applications/{application_id}/status` — Transition status (`uml3.svg`)

---

## 8. Deployment on Render + Neon/Supabase

A ready-to-use `render.yaml` is included at the repository root and a `Dockerfile` is included inside `backend/`.

1. Provision a PostgreSQL database on **Neon** or **Supabase** and copy its TLS connection string (`...?sslmode=require`).
2. Create a Web Service on **Render** pointing to `backend/` (or use the Blueprint `render.yaml`).
3. Configure environment variables:
   - `ENVIRONMENT=production`
   - `DATABASE_URL=<Neon/Supabase URL>`
   - `JWT_SECRET_KEY=<strong random 48+ char secret>`
   - `CORS_ORIGINS=https://<your-frontend>.vercel.app`
   - `GITHUB_API_TOKEN=<optional>`
4. Render automatically runs `alembic upgrade head && python -m app.db.seed && uvicorn app.main:app --host 0.0.0.0 --port $PORT` and monitors `/health`.
