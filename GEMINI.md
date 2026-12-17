# Hospital Appointment Management System

## Project Overview

This project is a Hospital Appointment Management System being developed as part of Stream B (AI-native development).

The system manages the complete appointment lifecycle between patients, doctors, reception staff, and administrators.

Current development is focused on building a strong domain model and correct appointment workflows before introducing advanced features.

---

## Core Entities

### Patient

Represents a person receiving medical consultation.

### Doctor

Represents a medical professional who provides consultations and has controlled appointment availability.

### Appointment

Represents a scheduled consultation between a patient and a doctor.

### Department

Represents a medical specialty such as Cardiology, Orthopedics, or General Medicine.

### Receptionist

Represents hospital staff responsible for booking and managing appointments.

### Admin

Represents users responsible for system configuration and management.

---

## Domain Rules

Appointments are the core business entity of the system.

A patient may have multiple appointments.

A doctor may have multiple appointments.

Each appointment belongs to exactly one patient and one doctor.

Appointments must be associated with a valid date and time slot.

Completed appointments must remain available for historical reference.

Cancelled appointments should remain stored for audit purposes.

---

## Appointment Status Lifecycle

Allowed statuses:

- PENDING
- CONFIRMED
- COMPLETED
- CANCELLED
- NO_SHOW

Valid transitions:

- PENDING → CONFIRMED
- PENDING → CANCELLED

- CONFIRMED → COMPLETED
- CONFIRMED → CANCELLED
- CONFIRMED → NO_SHOW

Invalid transitions should be prevented.

Completed appointments should not return to pending or confirmed states.

Cancelled appointments should not be reactivated.

---

## Critical Invariants

A doctor must not be double-booked for the same date and time slot.

A patient cannot create an appointment without selecting a doctor.

Every appointment must belong to a valid patient.

Every appointment must belong to a valid doctor.

Appointment history must not be deleted automatically.

Follow-up appointments should reference an existing appointment whenever applicable.

---

## Development Guidelines

Prefer simple and readable implementations.

Keep business rules separate from UI code whenever possible.

Avoid introducing unnecessary dependencies.

Use meaningful naming for entities, functions, and variables.

Preserve existing behaviour unless the specification explicitly requires a change.

For all new features, validation must include testing for actual functional success, not just ensuring automated tests pass.

---

## Things Never To Do

Never allow two confirmed appointments for the same doctor and slot.

Never bypass appointment status validation.

Never hardcode doctor availability inside UI components.

Never delete completed appointment records.

Never invent business rules that are not present in the specification.

Never assume appointment lifecycle transitions without checking the defined status flow.

---

## Implemented AI & Clinical Notes Features

### Clinical Notes & Role-Scoped PHI Exposure
- **Storage & Formatting:** `Appointment.clinical_notes_encrypted` stores Fernet-encrypted Markdown notes, writable/editable by `PRACTITIONER` users on `CHECKED_IN` and `COMPLETED` visits and rendered via the XSS-safe `clinical_markdown` Jinja filter (`app/utils.py`).
- **Patient Visibility:** Patients view their formatted clinical notes on `/appointments/view/<token>`.
- **Receptionist Redaction:** `CLINIC_RECEPTIONIST` receives `reason_for_visit`, `symptoms`, and `has_clinical_notes` (boolean only), displaying `"no clinical notes found"` or `"clinical note found, redacted for patient privacy"` without exposing note text; `CLINIC_ADMINISTRATOR` remains fully masked.

### One-Time Clinical Note Simplification (Gemini)
- **Endpoint & Caching:** `POST /api/v1/appointments/simplify` (token-protected) cleans the note (`clean_clinical_note_for_llm`), calls `AIService.simplify_clinical_note()`, and persists the validated JSON in `Appointment.simplified_notes_encrypted` (auto-cleared if `clinical_notes` is updated).
- **Versioned Prompt & Contract:** Uses `prompts/app/summarize/summarize_v1.md` and configurable `GEMINI_SUMMARIZE_MODEL` (default `gemini-3.5-flash-lite`) with `response_mime_type="application/json"` and strict schema validation (`validate_simplified_note`: `plain_summary`, `key_takeaways`, `next_steps`, `terms_explained`).
- **Testing Separation:** Offline tests (`.\venv\Scripts\python.exe -m pytest -q`) mock Gemini and exclude `tests/live/` via `pytest.ini` (`-m "not live"`). Live API tests run via `.\venv\Scripts\python.exe -m pytest tests/live -m live -v` and `.\venv\Scripts\python.exe scripts\eval_summarize.py`.

### 3-Layer Audience-Aware RAG Assistant
- **Floating Sidebar Widget:** Bottom-right **Ask Assistant** drawer (`templates/base.html`) available across patient and staff pages, scoped by viewer role (`patient`, `PRACTITIONER`, `CLINIC_RECEPTIONIST`, `CLINIC_ADMINISTRATOR`).
- **Layer 1 — Static FAQs:** Backend-managed curated Q&As in `knowledge/faqs.json` served via `GET /api/v1/assistant/faqs` (zero API calls).
- **Layer 2 — Semantic Q&A Cache:** `POST /api/v1/assistant/ask-cache` embeds cleaned queries (`clean_user_query`) with `GEMINI_EMBEDDING_MODEL` (`gemini-embedding-001`) and searches ChromaDB `qa_cache` scoped by `audience` and `policy_version` (`RAG_CACHE_THRESHOLD = 0.82`).
- **Layer 3 — Grounded RAG (`Try with AI`):** `POST /api/v1/assistant/ask-ai` runs hybrid retrieval (`0.70 * cosine + 0.30 * keyword_overlap`) over `knowledge/*.md` policy docs and 7 filtered `app/` code files (`app/services/rag_chunker.py`, logged to `logs/rag_chunks.json`), calls `AIService.answer_with_rag()` using `prompts/app/rag/assistant_v1.md` and `GEMINI_RAG_MODEL`, validates citations (`validate_rag_answer`), logs retrieval to `logs/rag_retrieval.jsonl`, and writes verified answers back to `qa_cache`.

---

## Expected Future Features

Doctor availability management.

Appointment rescheduling.

Appointment cancellation workflows.

Consultation notes.

Follow-up appointments.

Notifications and reminders.

Reporting and analytics.

Role-based access control.

---

## Quality Standards: Make It Fail

Before any work is considered complete, it must satisfy the "Make it fail" standard:

1. **A check you have only seen pass proves nothing**
   - Before declaring ready, test every assertion against:
     - The exact opposite of the correct answer.
     - An answer that uses all the right words to say the wrong thing (keyword matching vs. comprehension).
     - The empty or absent input.
     - A correct answer phrased differently from the one in your dataset.
   - If you cannot construct an input that makes your check fail, state this as a finding in the merge request.

2. **Running it is not the same as reading what came back**
   - Execute, then observe.
   - When a number moves, identify which case moved it. When it does not move, confirm it could have.
   - If a document contains the word "verification", it must be followed by what you observed, not what you expected.

3. **When you change the producer, the artifact is stale**
   - After any code change, list every impacted artifact (documents, prompts, baselines, result tables).
   - Verify every claim and number in those artifacts against the new code.
   - If the measurement mechanism changes, regenerate the baseline under the new measurement.
   - Every number in a document must have a file in the repository behind it, and that file must be committed on the current branch.

---

## Development Tools
- **Local CI Pipeline**: We maintain a custom CI script (`./run_ci.sh`) for comprehensive security and type-checking.
  - Usage: Run `./run_ci.sh` manually to generate a report.
  - Maintenance: After adding new features or hardening tests, update `run_ci.sh` to ensure all relevant test suites and security checks are included and correctly configured.