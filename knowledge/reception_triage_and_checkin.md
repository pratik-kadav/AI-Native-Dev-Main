---
audience: CLINIC_RECEPTIONIST
topic: Reception Triage, Check-In & Room Assignment
---

## Appointment Triage and Confirmation
Receptionists manage incoming `PENDING_VERIFICATION` requests on `/staff/reception` under Appointment Requests. A receptionist can confirm a valid request (`CONFIRMED`), propose a reschedule time (`PROPOSED_RESCHEDULE`), or cancel a request (`CANCELLED`). A doctor cannot be double-booked for the same date and time slot.

## Patient Check-In and Room Routing
For `SCHEDULED` or `CONFIRMED` appointments in Today's Patient Queue on `/staff/reception`, the receptionist selects an operational `ClinicRoom` and clicks Check In, transitioning the appointment to `CHECKED_IN`. A room cannot be double-booked for overlapping appointment slots. Receptionists can open View Chart to review the chief complaint and symptoms, while clinical notes remain redacted.
