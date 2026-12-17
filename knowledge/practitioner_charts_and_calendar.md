---
audience: PRACTITIONER
topic: Practitioner Dashboard, Calendar & Clinical Charts
---

## Doctor Dashboard and Calendar Feed
Practitioners view their daily patient queue and recent completed visits on `/staff/doctor`, backed by `/staff/api/v1/practitioner/calendar-feed`. Practitioners can only access charts and appointments assigned to them.

## Writing and Updating Formatted Clinical Notes
On `/staff/doctor/charts/<id>`, a practitioner can record clinical notes using Markdown formatting (`#` headings, `**bold**`, `*italic*`, `-` bullet lists, and `1.` numbered lists) with a live Write/Preview toggle. Saving notes on a `CHECKED_IN` visit marks it `COMPLETED`. Practitioners can also update clinical notes on `COMPLETED` visits; updating the note automatically clears any previously cached patient simplified summary so it can be regenerated cleanly.
