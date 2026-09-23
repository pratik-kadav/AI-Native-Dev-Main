# Architectural & Behavioral Critique of day1-baseline

**Target Branch Audited:** day1-baseline (Frozen Version)

**Total Defect Count Identified:** 5 Structural Gaps

## Class 1: Security Risks, Compliance, & Injection

- **Checklist Item Tied:** Strict Input Sanitization & Type Validation: Inbound data schemas enforce strict boundaries... AI code cannot skip validation by relying solely on client-side constraints.

- **Baseline Defect:** The application operates entirely without a server-side backend or API boundary. Files like copilot-In-line-form.html (Lines 63–76) and AppointmentBooking.html (Lines 83–120) contain purely client-side JavaScript validation rules. This allows any user to easily bypass parameter verification, modify structural input types, or submit empty parameters using basic browser development tool overrides.

## Class 2: Spoofing Prevention

- **Checklist Item Tied:** Spoofing Prevention: State mutations accept and authenticate identity variables on the server layer. Client-side input vectors cannot bypass permissions.

- **Baseline Defect:** Look at AppointmentBooking.html (Lines 22–32). The client form reads raw user selections directly from a plain dropdown element `(<select id="doctor">)`. Because there is no token validation or server verification layer, anyone can easily spoof appointment requests. Users can arbitrarily inject data into other profiles by altering form data before it executes.

## Class 3: Domain & Cross-Module Logical Correctness

- **Checklist Item Tied:** Interval and Boundary Correctness: Time calculations process continuous blocks and durations rather than exact matching string values.

- **Baseline Defect 1 (Horizon Blindness):** In AppointmentBooking.html (Lines 64–71), the script runs setMinDate() to lock the selection calendar to the current date. However, it completely lacks an upper ceiling constraint. This allows users to reserve dates out to infinity, leaving the database vulnerable to junk entries and unmanaged storage growth.

- **Baseline Defect 2 (Overlap Blindness):** In AppointmentBooking.html (Lines 131–142), the application displays a confirmation block using string interpolation without first executing a time-range overlap check. The script checks simple date strings rather than running a proper interval calculation. This means the system will blindly confirm overlapping duplicate bookings for the same doctor at the exact same hour.

## Class 4: Code Legitimacy & Quality

- **Checklist Item Tied:** Style & Formatting Adherence / Asset Integrity

- **Baseline Defect:** The landing card inside index.html (Line 18) contains a hardcoded relative anchor link pointing directly to AppointmentBooking.html. While this file was eventually added, the early code structure lacked a fallback configuration or a 404 handler, creating an unstable route if file dependencies changed.