---
audience: patient
topic: Patient Booking, Cancellation & Rescheduling
---

## Self-Booking and Initial Verification
Patients can book an appointment online at `/book` by selecting a practitioner and providing their first name, last name, date of birth, contact information (email or 10-digit phone number), preferred appointment time, reason for visit, and at least one symptom. New self-booked appointments start with status `PENDING_VERIFICATION` and receive a unique secure link (`/confirmation/<token>` and `/appointments/view/<token>`).

## 2-Hour Cancellation Lockout Rule
Patients can cancel their own appointment from their secure link (`/appointments/view/<token>`) only if the appointment is **more than 2 hours** before the scheduled `start_time` and is not already in a terminal status (`CHECKED_IN`, `COMPLETED`, or `CANCELLED`). Within 2 hours of the appointment start time, self-service cancellation is locked and the patient must contact clinic reception directly.

## Reschedule Proposals
If the clinic proposes a new appointment time, the appointment status changes to `PROPOSED_RESCHEDULE`. The patient can review the proposed time on `/appointments/view/<token>` and choose to accept or decline the reschedule proposal.

## Medical Emergencies and Urgent Care
Patients do **not** have to book a standard online appointment for a medical emergency. Normal online bookings start as `PENDING_VERIFICATION` for scheduled 30-minute outpatient slots. Emergencies are handled outside standard bookings through **Emergency Triage Preemption** (`/admin/preempt`), where a clinic administrator immediately locks a clinic room and practitioner for urgent arrival—evicting (`BUMPED`) any overlapping standard bookings if necessary. If you have an emergency, contact or alert clinic staff immediately rather than waiting for standard online booking.
