# Hospital Appointment Management System

A Flask, SQLAlchemy, and PostgreSQL hospital appointment scheduling system supporting stateless token-based patient booking, role-based staff workflows (Receptionists, Practitioners, Administrators), tamper-evident audit logging, and Gemini AI triage/intent helpers.

---

## Architecture & Project Structure

- **Backend:** Python 3.10+, Flask, Flask-SQLAlchemy, Flask-Migrate (Alembic), Flask-Login
- **Database:** PostgreSQL (production/dev) with in-memory SQLite fallback for local unit tests
- **Frontend:** Jinja2 server-side templates, Tailwind CSS (`static/dist/output.css`), and vanilla JS (`static/`)
- **Security:** Hybrid authentication (session-based RBAC for staff, HMAC-signed tokens for patients), Fernet encryption for PHI fields (`PHI_ENCRYPTION_KEY`), and hash-chained `AuditLog` entries

### Directory Layout

- `app/`: Core application package (`config.py`, `models.py`, `errors.py`, `exceptions.py`, `utils.py`, `routes/`, `validators/`, `services/`)
- `templates/`: Jinja2 views grouped by role (`auth/`, `patient/`, `staff/`, `admin/`, `base.html`, `admin_audit_logs.html`)
- `static/`: Frontend scripts and compiled Tailwind CSS (`dist/output.css`, `src/input.css`)
- `migrations/`: Alembic database migration scripts
- `tests/`: Automated pytest suite (`77` offline SQLite tests, `2` PostgreSQL-only skipped locally, `3` live API tests in `tests/live/` deselected by default)
- `knowledge/`: Curated backend FAQs (`faqs.json`) and audience-scoped policy Markdown docs for RAG
- `scripts/`: Operational, evaluation, and CI scripts (`run_ci.sh`, `reboot_db.sh`, `smoke_test.py`, `eval_summarize.py`, `doc_consistency_checker.py`)
- `adr/`, `specs/`, `prompts/`, `docs/`, `verifications/`: Traceability records, ADRs, specs/prompts archives, audit archive, and learning notes

### Services Layer (`app/services/`)

Business logic and transactional integrity live in `app/services/`, keeping `app/routes/` thin:

| File | Responsibility |
| :--- | :--- |
| `booking_service.py` | Core booking rules, practitioner/patient overlap checks, and room allocation |
| `appointment_service.py` | `AppointmentStateService` — appointment lifecycle transitions (confirm, cancel, reschedule, check-in, complete) and shared read-only lookups |
| `patient_service.py` | Patient lookup and creation |
| `dashboard_service.py` | Aggregated read queries for Practitioner, Receptionist, and Admin dashboards |
| `audit_service.py` | Hash-chained `AuditLog` recording for sensitive actions |
| `auth_service.py` | User authentication, password verification, and token handling |
| `ai_service.py` | Gemini (`google-genai`) intent classification, clinical note simplification (`simplify_clinical_note`), and grounded RAG (`answer_with_rag`) |
| `rag_chunker.py` | Boundary-aware chunker for `knowledge/*.md` policies and 7 safe `app/` code files, plus `knowledge/faqs.json` loader |
| `rag_service.py` | ChromaDB + NumPy hybrid retriever, audience- & version-scoped semantic Q&A cache, and JSONL retrieval logging |

---

## Visual Architecture & Flows

![Hospital Appointment & AI Assistant System Flow](docs/images/rag-and-clinical-architecture.jpg)

### 1. Appointment Lifecycle & Emergency Preemption
```mermaid
stateDiagram-v2
    [*] --> PENDING_VERIFICATION: Patient self-books (/book)
    [*] --> SCHEDULED: Receptionist books
    PENDING_VERIFICATION --> CONFIRMED: Receptionist confirms
    PENDING_VERIFICATION --> PROPOSED_RESCHEDULE: Propose new time
    PROPOSED_RESCHEDULE --> CONFIRMED: Patient accepts
    PENDING_VERIFICATION --> CANCELLED: Cancel (>2h lockout for patient)
    SCHEDULED --> CHECKED_IN: Assign operational ClinicRoom
    CONFIRMED --> CHECKED_IN: Assign operational ClinicRoom
    CHECKED_IN --> COMPLETED: Practitioner saves clinical notes
    SCHEDULED --> BUMPED: Admin Emergency Preemption (/admin/preempt)
    CONFIRMED --> BUMPED: Admin Emergency Preemption (/admin/preempt)
```

### 2. 3-Layer Audience-Aware RAG Assistant
```mermaid
flowchart TD
    U[User opens Ask Assistant sidebar] --> L1[Layer 1: Static FAQs<br/>knowledge/faqs.json - Zero API calls]
    U --> Q[User types custom question]
    Q --> C[Clean query: redact PII + escape delimiters]
    C --> L2[Layer 2: ChromaDB qa_cache<br/>Scoped by audience + policy_version]
    L2 -->|Similarity >= 0.82| HIT[Show Cached Answer +<br/>'Didnt help? Try with AI']
    L2 -->|Miss| MISS[Show 'Try with AI' button]
    HIT -->|Click Try with AI| L3
    MISS -->|Click Try with AI| L3[Layer 3: Hybrid Retrieval<br/>0.70 Cosine + 0.30 Keyword over 70 chunks]
    L3 --> LLM[Gemini Grounded Prompt<br/>prompts/app/rag/assistant_v1.md]
    LLM --> VAL[Validate JSON + Verify cited_chunk_ids]
    VAL -->|sufficient_context = true| SAVE[Return Answer + Write to qa_cache + Log JSONL]
    VAL -->|sufficient_context = false| REFUSE[Honest Refusal + Log JSONL]
```

### 3. Role-Scoped PHI & Clinical Note Simplification
```mermaid
flowchart LR
    DOC[Practitioner writes Markdown notes] --> ENC[(Fernet-Encrypted DB<br/>clinical_notes_encrypted)]
    ENC -->|Practitioner| FULL[Full Chart + Edit]
    ENC -->|Receptionist| REDACT[Chief Complaint & Symptoms only<br/>Notes redacted for privacy]
    ENC -->|Admin| MASK[All clinical PHI masked]
    ENC -->|Patient via /appointments/view/token| PAT[Formatted Clinical Notes]
    PAT -->|One-Time Click| SIMP[POST /api/v1/appointments/simplify<br/>summarize_v1.md + Gemini JSON]
    SIMP --> CACHE[(simplified_notes_encrypted<br/>Auto-cleared if doctor edits note)]
```

---

## How to Everything

### 1. First-Time Setup

1. **Create & activate a virtual environment:**
   - **PowerShell (Windows):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **Git Bash (Windows):**
     ```bash
     source venv/Scripts/activate
     ```
   - **Linux / macOS:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements-dev.txt
   ```

3. **Configure `.env`** in the repository root (never commit `.env`):
   ```env
   FLASK_SECRET_KEY=your-flask-secret-key
   PHI_ENCRYPTION_KEY=your-fernet-base64-key
   DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/appointment_db
   GEMINI_API_KEY=your-gemini-api-key
   ```
   Generate a valid `PHI_ENCRYPTION_KEY` if needed:
   ```bash
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```

4. **Initialize & seed PostgreSQL:**
   Ensure PostgreSQL is running and the `appointment_db` database exists, then run:
   - **PowerShell:**
     ```powershell
     $env:FLASK_APP = "app.py"
     .\venv\Scripts\python.exe -m flask db upgrade
     .\venv\Scripts\python.exe -m flask seed
     ```
   - **Bash:**
     ```bash
     export FLASK_APP=app.py
     python -m flask db upgrade
     python -m flask seed
     ```

---

### 2. Run the Web Application

- **PowerShell:**
  ```powershell
  .\venv\Scripts\python.exe app.py
  ```
- **Bash:**
  ```bash
  python app.py
  ```
- Open `http://127.0.0.1:5000` in your browser.

#### Key Routes
| URL | Purpose |
| :--- | :--- |
| `/` | Patient portal & practitioner directory |
| `/book` | Patient appointment booking form |
| `/settings` | Patient theme/settings |
| `/auth/login` | Staff login page |
| `/staff/doctor` | Practitioner queue & chart view |
| `/staff/reception` | Receptionist check-in, confirm, reschedule, cancel |
| `/admin/dashboard` | Admin dashboard, room management, and Emergency Triage Preemption (`/admin/preempt`) |
| `/admin/audit-logs` | Tamper-evident audit log viewer |
| `/api/v1/appointments/simplify` | One-time Gemini plain-language clinical note simplification (cached per note version) |
| `/api/v1/assistant/*` | 3-layer Assistant & RAG endpoints (`/faqs`, `/ask-cache`, `/ask-ai`) for the floating sidebar |

#### Seeded Development Accounts (`flask seed`)
| Role | Username | Password |
| :--- | :--- | :--- |
| Administrator | `admin` | `admin123` |
| Receptionist | `receptionist` | `receptionist123` |
| Practitioner | `doctor` | `doctor123` |

---

### 3. Run Tests

`tests/conftest.py` defaults to **in-memory SQLite (`sqlite:///:memory:`)** locally so running `pytest` never touches or drops your dev PostgreSQL database.

- **Run standard offline test suite (77 passed, 2 PostgreSQL-only skipped, 3 live deselected):**
  - **PowerShell:**
    ```powershell
    $env:PYTHONPATH = "."
    .\venv\Scripts\python.exe -m pytest -q
    ```
  - **Bash:**
    ```bash
    PYTHONPATH=. python -m pytest -q
    ```

- **Run live Gemini API tests & prompt evaluation (requires `GEMINI_API_KEY`):**
  ```powershell
  .\venv\Scripts\python.exe -m pytest tests/live -m live -v
  .\venv\Scripts\python.exe scripts/eval_summarize.py
  ```

- **Run ALL 68 tests (including PostgreSQL concurrency & atomic triage tests):**
  Point `TEST_DATABASE_URL` at a **dedicated** test database (not your dev `appointment_db`, since `conftest.py` drops tables after each test):
  - **PowerShell:**
    ```powershell
    $env:PYTHONPATH = "."
    $env:TEST_DATABASE_URL = "postgresql://postgres:yourpassword@localhost:5432/appointment_test_db"
    .\venv\Scripts\python.exe -m pytest tests -q
    ```
  - **Bash:**
    ```bash
    PYTHONPATH=. TEST_DATABASE_URL="postgresql://postgres:yourpassword@localhost:5432/appointment_test_db" python -m pytest tests -q
    ```

- **Run AI service end-to-end smoke test** (requires `GEMINI_API_KEY` and a migrated PostgreSQL DB):
  ```bash
  PYTHONPATH=. python scripts/smoke_test.py
  ```

---

### 4. Run CI, Security & Quality Checks

- **Fast security gate (Bandit + PHI exposure tests):**
  ```bash
  ./scripts/run_ci.sh --security-gate
  ```
- **Full local CI report (`mypy`, `pytest --cov`, `bandit`, `pylint`):**
  ```bash
  ./scripts/run_ci.sh
  ```
- **Verify documentation claims against code (`doc_consistency_checker.py`):**
  ```bash
  PYTHONPATH=. python scripts/doc_consistency_checker.py docs/audit-archive.md
  ```

---

### 5. Reset / Reboot the Dev Database

- **PowerShell:**
  ```powershell
  $env:FLASK_APP = "app.py"
  .\venv\Scripts\python.exe -m flask db stamp base
  .\venv\Scripts\python.exe -m flask db upgrade
  .\venv\Scripts\python.exe -m flask seed
  ```
- **Linux / Bash (with local PostgreSQL socket):**
  ```bash
  ./scripts/reboot_db.sh
  ```

---

### 6. Use Antigravity CLI (`agy`) with Repo API Key

To keep your global `agy` on Google Login while using `GEMINI_API_KEY` from `.env` inside this repository:

1. Ensure `.gemini/settings.json` (gitignored) contains:
   ```json
   {
     "modelProvider": "gemini"
   }
   ```
2. Launch `agy` with `.env` loaded and `--settings .gemini/settings.json`:
   - **Git Bash:**
     ```bash
     set -a && source .env && set +a
     agy --settings .gemini/settings.json
     ```
   - **PowerShell:**
     ```powershell
     Get-Content .env | ForEach-Object { if ($_ -match '^([^#=]+)=(.*)$') { [Environment]::SetEnvironmentVariable($matches[1].Trim(), $matches[2].Trim(), 'Process') } }
     agy --settings .gemini/settings.json
     ```

---

## Traceability & Documentation

- `specs/archive.md` & `specs/design-tokens.json`: Feature specifications and UI design tokens
- `prompts/archive.md`: AI-assisted development prompts
- `docs/audit-archive.md`: Consolidated verification reports, bug logs, and phase reflections
- `docs/decision-framework.md`: Decision framework and reference audits
- `docs/learning-notes.md`: Mistakes log and training observations (`MISLED.md` + `NOTES.md`)
- `docs/resolving-conflicts.md`: Git merge/rebase conflict guide
- `CONTRIBUTING.md`: Branching, review, and "make it fail" contribution standards
