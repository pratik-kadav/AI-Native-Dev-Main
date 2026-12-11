# Specifications Archive

Consolidated from 12 files.


---

<!-- Source: specs/B2.2.1-scaffold-spec.md -->

# Product Requirement Document (PRD)

---

## 1. Metadata & Execution Context

### Target Framework Stack
- Python 3.11+
- Flask Microframework

### Database Infrastructure
- PostgreSQL (ACID compliant transactional storage)

### Styling Architecture
- Tailwind CSS (Must inject variables from the `design-token.json` provided by the user)

### Compliance Domain
- Healthcare / HIPAA Alignment
- Strict PII/PHI protection required

---

## 2. Product Overview & Core Objectives

The objective is to scaffold a **Universal Hospital Appointment Management System**.  
The application handles:
- Patient scheduling
- Dynamic practitioner availability
- Clinic examination room allocation

**Goals:**
- Maximize clinic operational throughput
- Prevent scheduling double-bookings
- Prevent practitioner burnout
- Ensure data compliance and security

---

## 3. Actor Profiles & Role-Based Access Control (RBAC)

The system must explicitly enforce four distinct operational roles with zero permission bleeding. Standard username/password authentication applies only to clinical staff (Practitioners, Receptionists, Administrators).

### Role: PATIENT (Stateless / Token-Authenticated)

**Authentication Protocol:**  
- Stateless  
- No password or global account creation exists  
- Access to individual appointment data is strictly authorized via **unique, cryptographically secure URL tokens** generated per appointment

**Permissions:**  
- Search practitioners by department/real-time availability matrices **without authentication**  
- Execute self-booking workflows by submitting raw demographic data (Name, DOB, Contact Info)  
- View a **strictly isolated, read-only dashboard** of their own specific historical and upcoming appointments **exclusively via verified token validation**  
- Request appointment cancellations **directly from their token-validated view**

**Explicit Restrictions:**  
- Prohibited from browsing or viewing other records  
- Zero access to global lookup logs or multi-patient indices

### Role: PRACTITIONER (Doctor/Specialist)
- **Permissions:**
  - Authenticate to personal clinician portal
  - Declare recurring weekly availability matrices
  - Specify structural block-out dates
  - View chronological daily/weekly patient queueing panels
  - Access assigned patient check-in charts
  - Append post-visit clinical notes

### Role: CLINIC_RECEPTIONIST

**Operational Scope:**  
High-velocity front-desk client management and daily patient tracking.

**Permissions:**  
- Process manual walk-in registration and profile creations  
- Execute day-of check-ins and process patient arrivals  
- Dynamically allocate patients to open physical clinic rooms based on immediate availability  
- Trigger system-wide emergency triage preemption loops for urgent medical arrivals

### Role: CLINIC_ADMINISTRATOR

**Operational Scope:**  
System-level configuration management, structural logging, and policy overrides.

**Permissions:**  
- Full system administrative override access to bypass standard scheduling rules  
- Execute structural calendar manipulations, including managing global clinic hours, doctor shift rotations, and department closing blocks  
- Audit and update the configuration data for physical clinic rooms (e.g., changing room operational status, mapping rooms to departments)  
- Review systemic audit logs for security, role configuration adjustments, and user account escalations

---

## 4. Core Appflows & Functional Requirements

### Flow 1: Patient Self-Booking & Token Issuance Protocol
- **Discovery:**  
  Patient queries the engine filtering by medical department or doctor name.
- **Selection:**  
  System surfaces a list of active practitioners paired with dynamic availability vectors.
- **Intake Form:**  
  Patient completes an initial clinical intake card detailing the visit reason and symptoms.
- **Transaction & Provisioning:**  
  System commits the reservation via an atomic database operation, flags the slot as locked, and generates a cryptographically random access link (e.g., `/appointments/view/<secure_uuid_token>`).
- **Confirmation:**  
  The system displays this link on-screen as the singular mechanism for the patient to track or request changes to this booking in the future.

---

### Flow 2: Administrative Check-In & Room Matrix
- **Arrival:**  
  Upon patient arrival, the Clinic Administrator accesses the global daily ledger.
- **Status Shift:**  
  Administrator transitions appointment status from `SCHEDULED` to `CHECKED_IN`.
- **Room Routing:**  
  Administrator maps the patient record to an active, operational examination room.
- **Event Broadcast:**  
  The target practitioner's active treatment queue UI updates to surface the waiting patient.

---

### Flow 3: Emergency Triage Preemption (Override)
- **Trigger:**  
  A high-acuity emergency arrival requires immediate examination room and clinician allocation.
- **Override Action:**  
  Administrator selects an active room/practitioner slot and commands an **"Emergency Preemption"**.
- **Eviction:**  
  The system transitions the non-urgent appointment occupying that slot to a status of **`BUMPED`**.
- **Reschedule Loop:**  
  The evicted patient is flagged for higher-priority queue reallocation, and an automated notification payload is triggered to communicate the adjustment.

---

## 5. Strict Business Logic Invariants (The Guardrails)

The agent must programmatically enforce the following constraints. Do **not** allow client-side manipulation to bypass these server-side checks:

### The Three-Way Conflict Invariant
- A valid appointment booking requires **simultaneous availability** of:
  - An available Practitioner
  - An open/operational Clinic Room
  - The Patient
- If any single resource is committed to another block at timestamp `T`, the transaction must **fail and roll back**.

### The Self-Service Lockout Horizon
- Patients are **barred from modifying or canceling** an appointment within **2 hours** of the scheduled start time.
- Only accounts with **CLINIC_ADMINISTRATOR** privileges can override this constraint.

### Cryptographic Isolation of PHI
- Fields:
  - *Reason for Visit*
  - *Symptoms*
  - *Clinical Notes*
- These constitute **Protected Health Information (PHI)**.
- Must **never** be stored in plain text.
- Must **never** be emitted within standard debug logs or unauthenticated APIs.


---

<!-- Source: specs/B2.3.1-backend-feature-spec.md -->

# Backend Expansion Specification

## Target Feature: Cryptographic Audit Trail & Guarded Resource Allocation

### 1. New Feature: Tamper-Evident Ledger Audit Engine
To satisfy HIPAA compliance and ensure absolute data integrity for administrative overrides (such as the Emergency Triage Preemption), the backend must log all critical mutations into a cryptographic ledger.
- **The Invariant:** Each audit log row must contain a SHA-256 hash calculated from its own data concatenated with the hash of the immediate preceding log row (`parent_hash`). 
- If a row is modified or deleted by an unverified database process, the hash chain breaks, triggering an immediate systemic alert.
- **Scope:** This ledger must automatically intercept and record:
  1. Any appointment transition to `BUMPED` via the Emergency Override flow.
  2. Any manual room re-allocations executed by `CLINIC_ADMINISTRATOR` or `CLINIC_RECEPTIONIST`.

### 2. Mandatory Structural Remediation Rules
The codebase generation must resolve the following operational flaws discovered during review:

#### A. Database Level Pessimistic Locking (Anti-Race-Condition Guard)
- ALL availability checks (Patient, Practitioner, and Room) must explicitly employ database row-level locking (`.with_for_update()`) inside an atomic transaction block. 
- The system must physically lock rows on the `Patient`, `Practitioner`, and `ClinicRoom` schemas *before* evaluating the Three-Way Conflict Invariant.

#### B. Isolation of Environment Config & De-coupling of DDL
- **Zero Fallback Defaults:** The configuration layer (`config.py`) must throw a `RuntimeError` on startup if `FLASK_SECRET_KEY` or `PHI_ENCRYPTION_KEY` are missing from the environment.
- **Zero In-App Schema Inits:** Remove `db.create_all()` and data seeding algorithms completely from the Application Factory initialization logic (`__init__.py`). 

#### C. Exception Trapping & Data Redaction
- Global generic `except Exception` blocks that swallow tracebacks must be deleted. All database errors must use logging engines with `exc_info=True` and safely bubble up or re-raise explicit custom domain exceptions.
- Plaintext PII/PHI (such as Patient IDs, Symptoms, or Tokens) must be actively redacted using string masking patterns prior to landing in standard stdout logging fields.


---

<!-- Source: specs/B2.3.2-schema-spec.md -->

# Data Modeling and Schema Constraints Specification 
## Domain: Hospital Appointment Management System

### 1. Architectural Decisions & Structural Relationships
- **Appointment Table:** Serves as the central multi-tenant junction bridge mapping `Patient`, `Practitioner`, and `ClinicRoom`.
- **AuditLog Table:** Houses a tamper-evident sequential SHA-256 chain where each record strictly requires the tracking signature (`hash`) and the tracking ancestral parent context (`parent_hash`).

### 2. Hard Database-Level Invariants (Engine Enforcement)
To prevent generic CRUD vulnerabilities, the following rules are enforced directly at the relational database engine level rather than relying on application runtime validation:

- **Constraint 1 (Doctor Exclusivity):** Composite `UniqueConstraint('practitioner_id', 'start_time')` applied to prevent active schedule double-booking.
- **Constraint 2 (Room Exclusivity):** Composite `UniqueConstraint('room_id', 'start_time')` applied to guarantee a physical exam room cannot be shared concurrently.
- **Constraint 3 (State Constraint):** A relational `CheckConstraint` restricts the `status` column string characters strictly to the domain state enum options.
- **Constraint 4 (Audit Ledger Integrity):** Columns `hash` and `parent_hash` are marked explicitly as `NOT NULL` to ensure zero transactional gaps in the tracking pipeline.


---

<!-- Source: specs/B2.4.2-production-refactor-spec.md -->

# Architectural Refactoring Spec

## Layered Architecture Boundaries & Dependency Rules
Dependency flow must be strictly unidirectional: **Presentation -> Service -> Data Layer**.

### 1. Presentation Layer (`app/routes/`)
- **Responsibility:** Only HTTP/Presentation tasks (receiving requests, invoking validation, rendering responses).
- **Strict Constraints:**
    - FORBIDDEN: Direct DB queries (`.query`, `.add`, `.commit`).
    - FORBIDDEN: Core business logic or invariant checks.
    - FORBIDDEN: Raw data model instantiation.

### 2. Service Layer (`app/services/`)
- **Responsibility:** Orchestration, Domain Logic, and Invariant enforcement (e.g., Three-Way Conflict, Lockouts).
- **Strict Constraints:**
    - FORBIDDEN: Awareness of Flask request context (no `request`, `session`, `flash`, `redirect`, `abort`).
    - FORBIDDEN: Direct database manipulation (must use Model methods or Repository patterns).

### 3. Data & Integration Layer (`app/models/` & `app/validators/`)
- **Responsibility:** Persistence schemas, input sanitization contracts, and PHI cryptography.
- **Strict Constraints:**
    - Models are unaware of HTTP requests or Service orchestrations.
    - Validators only produce sanitized primitive DTOs (Data Transfer Objects).

## Security Controls: Output Encoding
To mitigate Cross-Site Scripting (XSS) risks, all application output must be context-aware encoded.

1. **Default Autoescaping:** All `.html` templates MUST utilize Jinja2’s default autoescaping.
2. **Explicit Bypass Constraints:**
   - The use of `|safe` or `Markup()` in templates is **FORBIDDEN** unless the instance is accompanied by a documented security review confirming the data source is trusted or sanitized.
3. **Contextual Encoding Requirements:**
   - **`<script>` Blocks/Inline JS:** Interpolating server-side data directly into `<script>` blocks is **FORBIDDEN**. All data passed to client-side scripts MUST be serialized via `json.dumps()` or injected into the DOM via `data-*` attributes and queried by the script.
   - **Inline Event Handlers:** The use of inline event handlers (e.g., `onclick`, `onmouseover`) is **FORBIDDEN** to prevent execution of injected JS strings.
   - **Programmatic Responses:** Any response built as a string (e.g., in a route or helper function) rather than rendered through a template MUST be explicitly escaped using `flask.escape()` before being returned to the client.

## Complete Secure Project Layout

```
hospital_management/
│
├── config.py                     # Securely loads environment variables (DB URLs, Keys)
├── run.py                        # Application entry point
│
└── app/
    ├── __init__.py               # App factory. Configures Flask, SQLAlchemy, CSRF protection
    │
    # ==========================================
    # 1. PRESENTATION LAYER
    # ==========================================
    ├── templates/
    │   ├── base.html             # Global secure layout (defines strict Content Security Policy)
    │   ├── appointments.html     # Dashboard to view appointments
    │   └── book.html             # Secure booking form
    │
    ├── static/                   # CSS and client-side JS (No business logic here)
    │
    ├── routes/                   # Blueprints routing HTTP traffic
    │   ├── __init__.py
    │   ├── auth_routes.py        # Login, logout, registration
    │   ├── patient_routes.py     # Patient actions (view medical history)
    │   └── appointment_routes.py # Scheduling endpoints
    │
    # ==========================================
    # 2. APPLICATION LAYER (Business Logic & Validation)
    # ==========================================
    ├── services/                 # The absolute "brain" of the app
    │   ├── __init__.py
    │   ├── auth_service.py       # Password hashing, MFA processing
    │   └── appointment_service.py# Handles slot collisions, doctor schedules, patient matching
    │
    ├── validators/               # Input sanitization
    │   └── appointment_forms.py  # WTForms or Pydantic definitions to clean input data
    │
    # ==========================================
    # 3. DATABASE LAYER (PostgreSQL Interface)
    # ==========================================
    ├── models/                   # Contains SQLAlchemy ORM Classes
    │   ├── __init__.py
    │   ├── user_model.py         # User, Doctor, Admin authentication data
    │   ├── patient_model.py      # Confidential patient clinical files
    │   └── appointment_model.py  # Appointment timestamps, statuses, and doctor assignments
    │
    # ==========================================
    # CROSS-CUTTING / SECURITY UTILITIES
    # ==========================================
    └── utils/
        └── decorators.py         # Custom decorators (e.g., @require_role('Doctor'))
```

---

## Structural Implementation Blueprint

### Service Layer Interface (`app/services/appointment_service.py`)
The `AppointmentService` class acts as the centralized manager for scheduling domain logic. It exposes static orchestration methods that isolate business rules from HTTP frameworks. 
- **Appointment Creation Process:** A method named `create_appointment` ingests primitive inputs (a dictionary containing patient DTO values, an integer for practitioner identification, a datetime object for the starting slot, and strings containing the booking reasons and clinical symptoms). It evaluates business invariants—such as scheduling collisions and booking limits—before passing clean parameters down to the database models for transaction execution.
- **Appointment Cancellation Process:** A method named `cancel_appointment` takes a unique integer appointment identifier. It executes verification against the database timeline to confirm the request falls outside the forbidden two-hour lockout horizon before altering the cancellation status.
- **Appointment Rescheduling Process:** A method named `reschedule_appointment` accepts an integer representing the existing appointment identifier, an integer for the new or verified practitioner identification, and a new datetime object representing the newly requested slot. The method evaluates scheduling invariants against the target slot (checking for three-way context collisions) and validates the timing threshold against lockouts. Upon verification, it modifies the original record's timestamps and statuses inside a discrete database transaction

### Validator Contract (`app/validators/appointment_forms.py`)
The application implements strict schema validation powered by the `AppointmentBookingSchema` class.

- **Data Schema Processing:** The schema enforces explicit `first_name`, `middle_name` (optional), and `last_name` fields.
- **Field Requirements:**
    - **Name:** Split into `first_name`, `middle_name`, `last_name` (all alphabetic).
    - **Contact Info:** Must be a valid email or 10-digit phone number.
    - **DOB:** Must be `YYYY-MM-DD` format.
    - **Start Time:** Must be `YYYY-MM-DDTHH:MM` format.
    - **Reason:** Minimum length of 5 characters.
    - **Symptoms:** Supports either a comma-separated list of `symptom_tags` or a raw string `symptoms` field. At least one must be provided.
- **Processing:** The `validate` method normalizes inputs, validates format/length, and returns a sanitized primitive dictionary ready for service layer consumption.

---

## Phased Execution Plan (Atomic Tickets)

1.  **[TICKET-1] Service Skeleton**: Initialize `app/services/appointment_service.py` with the defined `AppointmentService` interface.
2.  **[TICKET-2] Validator Contract**: Create `app/validators/appointment_forms.py` and enforce usage across all `app/routes/*.py` modules to centralize validation logic
3.  **[TICKET-3] Regression Testing Baseline**: 
    - **PREREQUISITE**: Before touching controllers, ensure `PYTHONPATH=. pytest tests/` passes 100% for all happy paths (Booking, Cancellation, Preemption).
4.  **[TICKET-4] Controller Refactor**: Strip all business logic and ORM queries from `app/routes/*.py`. Routes must now call `AppointmentService` methods and use `AppointmentBookingSchema`. 
    - **STRICT RULE**: Services MUST return clean DTOs or raise custom Exceptions. Services MUST NEVER access Flask context (`request`, `session`, `flash`).
5.  **[TICKET-5] Global Exception Mapping**: Add `flask` error handlers in `app/__init__.py` to catch `BookingConflictError` and standard `SQLAlchemy` errors.
6.  **[TICKET-6] Final Integration Test**: Run full suite to confirm behavioral parity after the layer boundaries are strictly enforced.


---

<!-- Source: specs/B2.7.1-settings-spec.md -->

# Technical Specification: Settings Page & Dark Mode Toggle (Deliberate Path)

## 1. Overview
Implementation of a production-grade Settings page featuring a persistent Dark Mode toggle. This implementation resolves the technical debt of the previous "Fast" implementation using a convergent, CSS-first architectural approach.

## 2. Technical Requirements
- **Entry Point:** Settings icon in the top navigation header.
- **Persistence:** Use cookies for cross-session and cross-page persistence, read server-side to prevent FOUC (flash of unstyled content).
- **Dark Mode Strategy:**
  - CSS-first: Use CSS custom properties (`--color-*`) defined in `input.css` as the single source of truth.
  - Runtime: `.dark` class toggled on `document.documentElement`.
  - Server-side: Inject `dark` class on `<html>` based on cookie.
- **Integration:** Centralized JS (`static/theme-manager.js`) handles client-side toggle state.

## 3. UI/UX
- **Settings Page:** Dedicated `/settings` route, publicly accessible.
- **Layout:** Clean, card-based layout adhering to the existing "Clinical Calm" design system.+
- **Toggle Component:** An accessible switch (`button`, `role="switch"`, `aria-checked`).

## 4. Implementation Steps
1. **Theme Setup:** Define adaptive CSS custom properties in `input.css`.
2. **State Management:** Implement `static/theme-manager.js` for toggle functionality.
3. **Route & View:** Register the `/settings` route and create `templates/patient/settings.html`.
4. **Header Integration:** Inject theme class in `base.html` from cookie.
5. **Testing:** Verify cookie persistence, accessibility, and theme switching.

## 5. Verification
- Manual verification of Dark Mode persistence across sessions/refreshes.
- Accessibility verification of the theme toggle switch.
- Verification that no layout regression occurred across all templates.


---

<!-- Source: specs/[P1][D3]B1.3.1-specs.md -->

# Appointment Cancellation Workflow

## Goal
Provide a workflow that allows a patient to cancel an existing appointment while maintaining appointment history and ensuring the doctor's time slot becomes available for future bookings.

## Constraints
- Only CONFIRMED appointments can be cancelled.
- Completed appointments cannot be cancelled.
- Cancelled appointments remain visible in history.
- Cancelling an appointment releases the doctor's slot.

## Acceptance Criteria
* A patient can cancel an appointment that is currently in the `CONFIRMED` state.
* When an appointment is cancelled, its status changes to `CANCELLED`.
* The cancelled appointment remains visible in the patient's appointment history.
* The cancelled appointment remains visible in the doctor's appointment history.
* The doctor's previously occupied slot becomes available for new bookings.
* An appointment in the `COMPLETED` state cannot be cancelled.
* An appointment already in the `CANCELLED` state cannot be cancelled again.
* The system displays an appropriate message when cancellation is successful.
* The system displays an appropriate error message when cancellation is not allowed.


## Non-Goals
- SMS notifications.
- Email notifications.
- Refund processing.
- Appointment rescheduling.
- Waitlist management.

## Worked Example
- Appointment ID: A1001
- Current Status: CONFIRMED
- Action: Cancel Appointment
- Expected Result:
    - Status becomes CANCELLED.
    - Doctor slot becomes available.
    - Appointment remains visible in history.


---

<!-- Source: specs/[P1][D3]B1.3.2-reviewed-plan.md -->

# Approved Implementation Scope

## Files To Modify

* richAppointmentStatus.js
* example-rich-appointment-status.html

## Implementation Steps

1. Add cancellation support to the appointment manager.
2. Allow cancellation only for appointments in the CONFIRMED state.
3. Prevent cancellation of COMPLETED or already CANCELLED appointments.
4. Update appointment status to CANCELLED when a valid cancellation occurs.
5. Record the cancellation in appointment history.
6. Release the associated appointment slot for future bookings.
7. Add a cancellation action in the example UI.
8. Display success and error messages for cancellation attempts.
9. Verify that cancelled appointments remain visible in history.
10. Add a lightweight verification test covering successful cancellation and rejection cases.

## Validation Rules

* The appointment must exist.
* The appointment must be in the CONFIRMED state.
* COMPLETED appointments cannot be cancelled.
* CANCELLED appointments cannot be cancelled again.

## Out Of Scope

* AppointmentBooking.html changes.
* Database validation of patients or doctors.
* Notification systems.
* Additional testing infrastructure.


---

<!-- Source: specs/[P1][D3]B1.3.3-precise-spec.md -->

# Doctor Availability Feature - Precise Specification

## Goal

Allow doctors to define available appointment slots that patients can book while ensuring availability follows the scheduling rules of the system.

## Constraints

* Availability can only be created between **08:00 and 18:00**.
* Each availability slot is **30 minutes** long.
* A doctor cannot create overlapping availability slots.
* Availability cannot be created for dates or times in the past.
* A slot that already contains a confirmed appointment cannot be marked as available.

## Acceptance Criteria

* Doctors can create, view, and remove availability slots.
* Attempts to create overlapping slots are rejected.
* Attempts to create availability outside business hours are rejected.
* Attempts to create availability in the past are rejected.
* Patients can only book appointments within available slots.
* Availability updates are reflected immediately in the UI.

## Non-Goals

* Recurring weekly schedules.
* Calendar synchronization.
* Timezone conversion.
* Email or SMS notifications.

## Worked Example

**Input**

Doctor creates availability for **15 July 2026, 09:00–09:30**.

**Expected Result**

The slot is added successfully and becomes available for appointment booking.

**Input**

Doctor attempts to create another slot from **09:15–09:45**.

**Expected Result**

The request is rejected because it overlaps an existing availability slot.


---

<!-- Source: specs/[P1][D3]B1.3.3-vague-spec.md -->

# Deliberately Vague Specification (Exercise Artifact)

This document is intentionally vague for Ticket B1.3.3.

It is **not** the implementation specification.
Its purpose is to demonstrate how vague requirements lead to incomplete AI-generated solutions.

The implementation should follow:
`[P1][D3]B1.3.3-precise-spec.md`

# Doctor Availability Feature

## Goal

Create a doctor availability feature.

Doctors should be able to set their availability and patients should be able to see available times.

The system should help manage appointment scheduling and prevent confusion.

The feature should be easy to use and display availability clearly.


---

<!-- Source: specs/[P1][D4]B1.4.1-appointment-reschedule-spec.md -->

# Appointment Rescheduling

## Goal

Allow patients to reschedule an existing appointment.

## Constraints

- Only PENDING or CONFIRMED appointments can be rescheduled.
- COMPLETED, CANCELLED, and NO_SHOW appointments cannot be rescheduled.
- The new slot must be available.
- The new slot must not create a scheduling conflict.
- The original appointment history must record the reschedule.

## Acceptance Criteria

- Valid appointments can be rescheduled.
- Invalid status changes are rejected.
- Conflicting time slots are rejected.
- Appointment history records the previous and new date/time.

## Non-Goals

- Notifications
- Calendar integration
- Payment handling

## Worked Example

Appointment A is CONFIRMED for 10:00.

Patient reschedules to 11:00.

Expected result:
- Appointment time changes.
- Status remains CONFIRMED.
- History records the change.


---

<!-- Source: specs/[P1][D4]B1.4.1-critical-review.md -->

# Critical Review – Appointment Rescheduling Feature

## Review Before Running the Code
## Finding 1 – Doctors manually adding availability slots.

### Issue:
The implementation requires doctors to manually add every available time slot.

### Why it matters:
In a real hospital, doctors usually have predefined working hours. Availability should be derived from these schedules rather than entered slot by slot. 

### Suggested improvement:  
Generate appointment slots automatically from the doctor's working schedule and only allow exceptions such as leave, emergency blocks, or overtime to modify availability.

---

## Finding 2 – Same-Time Reschedule Allowed

### Observation

The implementation allows an appointment to be rescheduled to the exact same datetime.

### Why it matters

This creates unnecessary history entries without any actual change.

### Suggested Fix

Reject reschedule requests when the new datetime matches the existing appointment time.

---

## Finding 3 – UI Input Validation Is Weak

### Observation

The example UI accepts values directly from `window.prompt()`.

### Why it matters

Invalid dates or malformed times can be entered before reaching the validation logic.

### Suggested Fix

Use validated form inputs or validate the entered values before attempting the reschedule.

---

## Finding 4 – Audit History Is Minimal

### Observation

The history records only the previous datetime, new datetime, actor, and note.

### Why it matters

Hospital systems often require a more complete audit trail, including who performed the action and the reason for the change.

### Suggested Fix

Record additional audit information where appropriate.

---

## Finding 5 – Generic Error Handling

### Observation

All failures throw generic `Error` objects.

### Why it matters

The UI cannot distinguish between validation errors, scheduling conflicts, and unexpected internal failures.

### Suggested Fix

Use more specific error types or error codes.

---

# Findings After Running the Code

Running the feature confirmed that rescheduling works correctly for valid appointments.

Additional observations made after execution:
* Invalid date and time values are only detected after submission.
* The UI depends on browser prompt dialogs, making input errors easy.
* Success and failure messages are displayed correctly.


---

<!-- Source: specs/[P1][D7]B1.7.1-booking-logic-and-confirmation-spec.md -->

# Hospital Management MVP — Recurring & Slot Engine Specification
## 1. Goal
Provide a robust scheduling engine that allows patients or receptionists to book recurring medical appointments while preventing double-bookings, managing doctor availability, and handling scheduling conflicts cleanly using an atomic transactional boundary.

## 2. Global Engine Constants
- `SLOT_MINUTES = 30`
- `BUSINESS_START = "08:00"`
- `BUSINESS_END = "18:00"`
- `MAX_HORIZON_DAYS = 90`
- `CONFLICT_THRESHOLD_PCT = 30.0`

## 3. Data Models (Python Structural Definition)
```python
DOCTORS = {
    "doc_alice": {
        "id": "doc_alice",
        "name": "Dr. Alice Smith",
        "master_shifts": [
            {"weekday": 0, "start": "09:00", "end": "17:00"},
            {"weekday": 1, "start": "09:00", "end": "17:00"},
            {"weekday": 2, "start": "09:00", "end": "17:00"},
            {"weekday": 3, "start": "09:00", "end": "17:00"},
            {"weekday": 4, "start": "09:00", "end": "16:00"},
        ],
        "exceptions": [
            {"date": "2026-07-14", "type": "leave", "start": "00:00", "end": "23:59", "reason": "Conference"}
        ]
    }
}

APPOINTMENTS = []
AUDIT_LOGS = []
```

## 4. Route Execution Logic: `POST /book`
### A. Authentication & Authorization Gates [SECURITY HARDENING]
- **Session Check**: The system must intercept the request and verify an active user session exists. If missing, immediately return HTTP 401 Unauthorized.
- **Role Enforcement Rule**: The system must inspect the session user token payload. Only accounts containing the explicit role mapping `role: "receptionist"` are authorized to invoke data modifications on this route. If any other role profile (including `doctor`) attempts to submit this form, abort execution and return HTTP 403 Forbidden.

### B. Input Validation Schema [ROBUSTNESS EXTENSION]
Before running business calculations, all payload strings must conform to these strict criteria. Any validation failure terminates the request immediately with `ERR_INVALID_INPUT`:
- `doctor_id`: Must match an active key string present in the `DOCTORS` global dictionary.
- `date`: Must strictly match the `YYYY-MM-DD` ISO regex pattern and represent a valid calendar date.
- `time_slot`: Must match the standard `HH:MM` format and align with a valid 30-minute block boundaries.
- `is_recurring`: Boolean evaluation. If true, the following sub-parameters are enforced:
  - `frequency`: String enum constraint restricted exclusively to: `['daily', 'weekly', 'bi-weekly']`.
  - `occurrences`: Integer conversion parsing between a minimum floor of `2` and a hard ceiling of `12`.

### C. Transaction Boundary & Calculation Engine [CLARIFICATION ADDITION]
- **The Atomic Isolation Phase**: To prevent corrupt database writes, the engine implements a two-phase transactional boundary. The system calculates all proposed future target dates and runs evaluations in an isolated temporary array memory buffer first. No direct modifications are written to the live `APPOINTMENTS` data structure during iteration.
- **Horizon Guard Constraint**: Verify that no calculated future sequence date exceeds `MAX_HORIZON_DAYS` from the current calendar date. If breached, return `ERR_INVALID_INPUT`.
- **Conflict Calculation Equation**: Evaluate each isolated target date against master shifts, exceptions, and existing appointments (`status != 'CANCELLED'`).
  `Conflict Rate = (Count of Conflicted Slots / Total Count of Requested Slots) * 100`
- **Branch A (Atomic Rejection)**: If Conflict Rate > `CONFLICT_THRESHOLD_PCT` (30.0%), the transaction is rejected completely. The temporary memory array is wiped out, and zero records are saved to the live `APPOINTMENTS` structure. Return `ERR_SERIES_BLOCKED`.
- **Branch B (Partial/Full Success)**: If Conflict Rate <= 30.0%, the series transaction is approved. A unique `series_id` string is generated. All unconflicted valid slots are written to the global `APPOINTMENTS` array with an initial status of `PENDING`. Conflicted slots within this approved series are skipped entirely, keeping data integrity intact. Return `PARTIAL_SUCCESS_BOOKING` alongside the exact array list of skipped dates

## 5. UI Layout & Flash Mappings
- `ERR_SERIES_BLOCKED` -> Red Banner: "Booking Failed: Over 30% of your recurring dates have conflicts. Series aborted."
- `PARTIAL_SUCCESS_BOOKING` -> Amber Banner: "Series created! However, some dates were skipped due to scheduling conflicts."
- `SUCCESS_BOOKING` -> Green Banner: "All recurring appointments successfully scheduled!"

## 6. Verification Milestones
- **Milestone 1**: Implement dynamic target date calculation ranges for daily, weekly, and bi-weekly frequencies up to 12 occurrences.
- **Milestone 2**: Build the 30% conflict calculation loop to route booking payloads into Branch A (atomic rollbacks) vs Branch B (partial success writes).
- **Milestone 3**: Update `book.html` templates to handle array-based flash feedback loops for skipped dates using amber visual styles.
