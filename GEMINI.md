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