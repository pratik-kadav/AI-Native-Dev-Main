---
audience: all
topic: Clinical Notes, Plain-Language Summary & Privacy
---

## Patient Access to Clinical Notes and Simplify Notes
After a visit, patients can view their doctor's formatted clinical notes on their private appointment link (`/appointments/view/<token>`). If clinical notes are recorded, patients can click the **Simplify Notes** button once to generate a calm, plain-language summary (Plain Summary, Key Takeaways, Next Steps, and Medical Terms). The simplified summary is saved for that note version so refreshing the page does not make repeat AI calls.

## Role-Scoped Clinical Privacy and Redaction
Clinical notes are encrypted at rest. Only the assigned `PRACTITIONER` can write or read full clinical note text inside the staff portal. `CLINIC_RECEPTIONIST` users can see the patient's chief complaint (`reason_for_visit`) and reported `symptoms`, but clinical note text is strictly blocked and replaced with `"no clinical notes found"` or `"clinical note found, redacted for patient privacy"`. `CLINIC_ADMINISTRATOR` users remain fully masked from clinical PHI.
