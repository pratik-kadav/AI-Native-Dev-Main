# ADR 0002: AI-Native Generation Classification

## Context
As an AI-assisted development project, we leveraged AI tools for significant portions of the codebase. To maintain accountability, we must distinguish between parts that were generated freely vs. parts that were heavily reworked or authored manually.

## Decision
We classify codebase components into three categories: **Generated**, **Reworked**, and **Authored**.

| Component | Classification | Reasoning |
| :--- | :--- | :--- |
| **UI Templates** | Generated | Generic structure and layout; low business risk. |
| **Boilerplate/Plumbing** | Generated | Standard Flask/SQLAlchemy patterns; high predictability. |
| **Appointment Service Logic** | Authored/Reworked | Domain-specific rules, locking, and validation are high-risk; required manual rigor. |
| **Authentication/RBAC** | Reworked | Security-critical; generated foundations required hardening and manual validation. |
| **Test Suite** | Reworked | Generated foundations required manual adjustment for edge cases and robust concurrency simulation. |

## Consequences
- **Positive:** Clear provenance of critical business logic; improved auditability for reviewers.
- **Negative:** Documentation overhead; requires consistent tracking during future development.
