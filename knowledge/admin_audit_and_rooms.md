---
audience: CLINIC_ADMINISTRATOR
topic: Clinic Administration, Rooms & Audit Ledger
---

## Clinic Rooms and Operational Oversight
Clinic administrators manage rooms and system configuration on `/admin/dashboard` and can toggle room operational status via `/admin/rooms/toggle/<room_id>` (requires `confirm_override=true`). Rooms marked non-operational cannot be assigned during patient check-in. Administrators do not have access to clinical PHI (reason for visit, symptoms, or clinical notes).

## Emergency Triage Preemption
Emergencies are handled outside normal appointment bookings via **Emergency Triage Preemption** on `/admin/dashboard` (`POST /admin/preempt`, requiring `confirm_override=true`). Triggering preemption immediately locks the selected `ClinicRoom` and `Practitioner` for an urgent `EMERGENCY_TRIAGE_PATIENT` visit (`CHECKED_IN`) and evicts (`BUMPED`) any overlapping standard bookings, recording `APPOINTMENT_EVICTED_EMERGENCY` and `EMERGENCY_TRIAGE_PREEMPTION` in the audit ledger.

## Cryptographic Audit Ledger
Every appointment state transition—booking, confirmation, check-in, completion, cancellation, and clinical note update—records an entry in the `AuditLog` table on `/admin/audit-logs`. Each entry is SHA-256 hash-chained to the previous entry via `parent_hash`, and patient names are automatically redacted from log details.
