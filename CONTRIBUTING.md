# Contributing & Community Feedback

Welcome! This project is an open, evolving **Hospital Appointment Management System** with role-based workflows, encrypted clinical notes, one-time Gemini note simplification, and a 3-layer audience-aware RAG assistant.

Whether you want to test the app, pitch an idea, rate the experience, or follow the structured build path, you are warmly invited to contribute.

---

## 1. Report a Bug (No Spoilers!)
Found something broken, confusing, or behaving unexpectedly? **Point out the bug—without telling me the exact file, line number, or solution.** I want to track it down and solve it myself.

When opening a bug report or sharing feedback, just include:
- **Role / Page:** (e.g., Patient on `/book`, Receptionist on `/staff/reception`, Doctor on `/staff/doctor/charts/<id>`, Assistant sidebar)
- **What you did:** Short steps to reproduce
- **What you expected:** How it should have behaved
- **What actually happened:** The symptom, status code, or UI issue you saw

---

## 2. Propose a New Concept or Feature
Have an idea that would make the clinic workflow safer, clearer, or smarter? Describe the concept:
- **Who it helps:** Patient, Receptionist, Practitioner, or Administrator
- **The problem:** What gap or friction exists today
- **The idea:** How the feature should work from the user's perspective
- **Safety / Privacy note:** Any PHI or access-control boundaries to keep in mind

---

## 3. Rate the Project (Feature-by-Feature Scale)
If you tried the app, you can rate each feature using this **1–5 scale** so we know where to focus next:

| Score | Meaning |
| :---: | :--- |
| **1** | **Broken / Unusable** — Fails or blocks the workflow |
| **2** | **Rough / Confusing** — Works partially, hard to use or unclear |
| **3** | **Functional** — Gets the job done, needs polish |
| **4** | **Solid & Reliable** — Clean, intuitive, handles edge cases well |
| **5** | **Standout** — Seamless, thoughtful, and production-grade |

### Feature Scorecard Template
Copy and fill this out when sharing a review:

- **Patient Self-Booking & Conflict Checks** (`/book`, `/api/book`): `[ /5 ]`
- **Patient Link, 2-Hour Lockout & Reschedule Flow** (`/appointments/view/<token>`): `[ /5 ]`
- **Receptionist Triage, Check-In & Clinical Note Redaction** (`/staff/reception`): `[ /5 ]`
- **Practitioner Dashboard, Calendar & Formatted Charts** (`/staff/doctor`): `[ /5 ]`
- **One-Time Clinical Note Simplification** (`Simplify Notes`): `[ /5 ]`
- **3-Layer Audience-Aware RAG Assistant** (`Ask Assistant` sidebar): `[ /5 ]`
- **Admin Rooms, Emergency Triage Preemption & Audit Ledger** (`/admin/dashboard`): `[ /5 ]`
- **Overall Project Rating**: `[ /5 ]`
- **Notes / Suggestions**: *(optional)*

---

## 4. Want the Structured Work Items?
If you'd like to follow through the project step by step—from core domain modeling and security/PHI controls to AI structured output, RAG, and evaluation—**feel free to reach out and ask for the structured Work Items**. Anyone is welcome to use them to learn, practice, or build their own version.
