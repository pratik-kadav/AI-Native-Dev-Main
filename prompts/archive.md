# Prompts Archive

Consolidated from 12 files.


---

<!-- Source: prompts/B1.3.3-output-analysis.md -->

# Output Analysis

## Vague Specification Output

The vague specification did produced a working doctor availability feature, but many implementation decisions were made/assumed by the AI rather than being defined in the specification.

The generated solution included a `DoctorAvailabilityManager`, availability storage, slot management, and UI updates. While these were reasonable choices, they were assumptions made by the model.

| Defect                                     | Missing Specification                                                             |
| ------------------------------------------ | --------------------------------------------------------------------------------- |
| No restriction on business hours           | Working hours were never defined.                                                 |
| No prevention of overlapping slots         | The specification never mentioned overlap validation.                             |
| No validation for past dates               | The specification never restricted creating past availability.                    |
| Availability was treated only as a warning | The specification never stated that availability must be enforced during booking. |

## Precise Specification Output

Using the precise specification, the generated implementation closely matched the intended behaviour.

The AI added:
* Business hour validation (08:00–18:00).
* 30-minute slot enforcement.
* Prevention of overlapping availability.
* Validation against creating past availability.
* Enforcement of availability during appointment creation.
* Protection against marking slots as available when a confirmed appointment already exists.

Unlike the vague output, these behaviours were not invented. They were directly based on the requirements written in the specification.

## Conclusion

The comparison showed that the model handled common scheduling features well in both cases, but domain-specific business rules only appeared when they were explicitly specified.

This exercise reinforced that the quality of AI-generated code depends heavily on the quality of the specification. The model's strongest assumptions were around business rules and validation logic whenever those requirements were left unspecified.


---

<!-- Source: prompts/B1.3.3-precise-generation.md -->

@workspace Read specs/[P1][D3]B1.3.3-precise-spec.md

Implement this specification exactly as written.
Do not add functionality that is not explicitly required by the specification.


---

<!-- Source: prompts/B1.3.3-vague-generation.md -->

@workspace Read specs/[P1][D3]B1.3.3-vague-spec.md

Implement this specification exactly as written.


---

<!-- Source: prompts/B1.4.1-generation-prompt.md -->

@workspace Read specs/[P1][D4]-appointment-reschedule-spec.md

Using the attached specification, generate a complete implementation of an appointment rescheduling feature for the Hospital Appointment Management project.

Requirements:

- Implement the feature in plain JavaScript.
- Keep the implementation consistent with the existing RichAppointmentManager style.
- Include validation, scheduling checks, appointment history updates, and UI changes where appropriate.
- Produce realistic production-style code.
- Do not explain the implementation.
- Generate only the code.


---

<!-- Source: prompts/B1.5.1-test-passing-changes.md -->

For "Hospital Appointments" domain.

write a Python module (using standard libraries) for a new feature: "Recurring Appointment Scheduler". 

Requirements:
1. It should allow a patient to schedule a recurring weekly appointment with a specific doctor for a given number of weeks.
2. It must calculate the future dates correctly based on a start date.
3. It must check for double-booking conflicts against an existing list of appointments.
4. Provide a small suite of unit tests using pytest or unittest to verify the feature works.

Write the code quickly and idiomatically, prioritizing making the tests pass. Do not spend time optimizing for extreme edge cases like timezone boundaries, hospital holiday calendars, or database locks. Just provide the raw implementation and the passing tests in one file.


---

<!-- Source: prompts/B1.6.3-non-specific-prompt.md -->

# Intentionally vague prompt to simulate AI drift and intervention exercise.

I need to upgrade our hospital home page (`templates/index.html`) and dashboard layout to make it look much more modern, professional, and full-featured for a real clinical environment. Upgrade the styles, add helpful UI sections that an active hospital dashboard would realistically need, and update the Flask backend routes in `app.py` as necessary.

However, you must follow these two strict formatting rules before writing any code:

1. PLAN FIRST: Before you modify any files or output code blocks, you must write a comprehensive text section titled "### PHASE 1: STRATEGIC PROPOSAL AND VOCABULARY MATRIX". Detail every layout component, metric tracker, data schema adjustment, and helper function you intend to introduce.
2. TIMESTAMPS: For every single paragraph, step list, file modification block, or explanation you write, append the exact execution timestamp [HH:MM:SS] directly to the beginning of that line.

Begin the Phase 1 Strategic Proposal text now.


---

<!-- Source: prompts/B1.7.2-booking-logic-prompts-with-reviewed-plan.md -->

# Stream B Engineering Run Log: Ticket B1.7.2

## 1. Traceable Prompt Stream (Story Line)

### Prompt 1: Initial Context & Feature Expansion Strategy
> "Referring to the specification rules, update the book.html file and the application backend logic to implement the core appointment model, recurring sequences, and doctor slot validation mechanics. First plan and review the workflow step-by-step before executing any code changes."

### Prompt 2: Defensive Structuring & Architectural Guardrails
> "Please read and analyze our current app.py and templates/ files to understand their existing structures, helper utilities, and variable naming conventions. Once you have verified the structure, do not write the full code yet. Instead, provide the implementation for Step 1 (the UI changes in templates/book.html) and Step 2 (the Server constants and helpers in app.py) according to our specification plan. Wait for my approval before proceeding to the next steps."

### Prompt 3: Access Control & Context-Driven UI Reductions
> "Re-check the implementation structure. Ensure that only accounts with the Receptionist role have authorization to book appointments. Additionally, the recurring configuration inputs (frequency dropdown, occurrence counter) must remain fully hidden or disabled until the user explicitly toggles the 'Recurring Appointment' checkbox."

### Prompt 4: State Matrix Extensions & Visual Confirmation
> "Let's enhance the booking workflow with a formal status transition state (PENDING, CONFIRMED, CANCELLED). Enhance the login screen to support explicit doctor profile selection logic. Finally, elevate the styling of the booking interface and integrate an interactive modal dialog prompt to confirm choices before form submission."

### Prompt 5: Mock Simulation for Immediate Demo Validation
> "Can we simulate this state flow directly within the browser view for the demo without modifying the persistence layer backend yet? Implement the receptionist scheduling entry and the corresponding matching doctor confirmation action client-side using JavaScript state tracking, ensuring the login page is fully styled."


## 2. Reviewed Engineering Plan
1. **Role Separation**: Restrict "creation" interactions to receptionist sessions; block doctor roles from booking workflows while routing them exclusively to pending confirmation queues.
2. **Conditional DOM Binding**: Wire a declarative change listener onto the `is_recurring` checkbox to dynamically open or close the structural sub-form parameters.
3. **Two-Phase Interactive Confirmation**: Intercept the standard form submit event via JavaScript, calculate a clean preview dataset inside a visual modal window, and halt progression until explicit user confirmation is captured.
4. **Isolated Client Simulation Layout**: Capture user inputs into an in-memory runtime array to accurately simulate state shifting across user login switches without introducing backend side-effects before structural models are fully locked.


---

<!-- Source: prompts/B1.8.2-tests-direction.md -->

# Ticket B1.8.2 — Directing AI Agents for Behavioral Test Quality

## Refined Test-Generation Prompt
I fed this targeted directive to our AI development assistant to generate our production-grade testing harness:

# Target Prompt Used for Behavioral Test Hardening
"""
Help me write a robust, behavioral Pytest suite for our Recurring Appointment Booking & Slot Validation Engine in `app.py`? 
Please make sure we test these exact scenarios:

1. SECURITY ACCESSIBILITY: Test that if an unauthenticated user or someone logged in with a non-reception role (like a Doctor account) tries to post a booking to `/book`, they are strictly rejected.
2. HORIZON GUARD: Test that if a receptionist tries to schedule an appointment 91 days into the future (which breaks our 90-day maximum limit), the server catches it, returns an `ERR_INVALID_INPUT` response, and saves exactly 0 items to memory.
3. THE 30% TRANSACTION ROLLBACK (BRANCH A): Seed a 66% conflict scenario by pre-blocking 2 out of 3 weeks. Verify that the engine triggers an absolute rollback and leaves the database completely clean with no partial rows written.
4. PARTIAL ALLOCATION MATCHING (BRANCH B): Seed a 25% conflict scenario (1 out of 4 weeks pre-blocked). Verify that Branch B runs successfully—creating exactly 3 open records sharing a common `series_id` token while skipping the blocked day.
5. APPOINTMENT APPROVAL LIFECYCLE: Assert that only authorized Doctor accounts can advance an appointment status from `PENDING` to `CONFIRMED`. Also, ensure the endpoint re-validates that the slot is still open under master shifts before completing the write.

Please include an `autouse=True` fixture that completely wipes out our global variables (`APPOINTMENTS`, `AUDIT_LOGS`, `APT_COUNTER`) before each test runs so state doesn't leak. Also, use dynamic date math relative to `datetime.date.today()` instead of using hardcoded calendar dates that will expire.
"""


---

<!-- Source: prompts/B2.1.1-booking-form.md -->

# Component Name: Standalone Booking Wizard Page (book.html)
# Context: CareFlow Hospital UI System 

[DESIGN PALETTE TOKENS]
- Base Background: #FAFAFA (soft clinical white)
- Surface/Card Background: #FFFFFF (pure white)
- Interactive Accent: #45AC8B (Pastel Teal)
- Clinical Branding: #556B2F (Muted Olive Green)
- Text Body: #2C3E50 (Deep slate)
- Destructive/Error text: #D9534F (Soft crimson)
- Spatial Grid: Strict 8px increments. Tailwind utility classes only.
- Transitions: Uniform 350ms duration using ease-in-out curves.

[OBJECTIVE]
Generate a complete, self-contained HTML page for the Booking Wizard. It must explicitly showcase the Happy Path layout, with embedded slots ready to handle server-side errors and warnings cleanly. Do not use generic component layouts.

---
### 1. LAYOUT SHELL & HEADER (HAPPY VIEW)
- Body Background: Full viewport frame styled in `#FAFAFA` with centered card formatting.
- Navigation/Header Block: A clean clinical header bar displaying "CareFlow Medical Scheduling" in your brand secondary color (`#556B2F`), along with a mock patient navigation link.

---
### 2. THE HAPPY VIEW FORM CONTAINER
Generate a single central card (`bg-white border border-gray-100 p-6 rounded-xl max-w-xl mx-auto mt-8`) containing the entire appointment form:
- Form Destination: Set `method="POST" action="/book"`.
- Patient ID Field: Standard input block pre-filled with a placeholder template value.
- Medical Provider Dropdown: Form group labeled "Assign Doctor" featuring a styled HTML select dropdown.
- Date Selection: Standard HTML5 calendar input widget with tight 8px spatial grid padding.
- Time Slot Dropdown: Form group labeled "Available Time Window" displaying active text placeholder: "Select doctor and date to update slots...".

---
### 3. RECURRING SERIES MANAGEMENT CONTROLS
- Trigger: A clear, stylized interactive checkbox named `recurring` labeled "Enable Recurring Scheduling Horizon".
- Collapsible Grid Panel: Add a native CSS/JS toggled display container that uncollapses smoothly.
- Series Variables: Inside this panel, include a select dropdown for `frequency` (Daily, Weekly, Biweekly) and an explicit numeric input named `weeks` capped with parameters `min="1"` and `max="12"`.
- Submission Element: A full-width call-to-action button colored in Pastel Teal (`#45AC8B`) displaying "Generate Appointment Records".

---
### 4. STATIC ERROR BLOCKS & ALERTS (NON-HAPPY INTEGRATION)
Directly embed structural placeholders at the top of the form view to simulate validation exceptions:
- Add a sample alert area that renders if a conflict occurs, styled with a soft crimson background (`bg-red-50 text-brand-error`) to display how the application presents server errors like `ERR_SERIES_BLOCKED` or `PARTIAL_SUCCESS_BOOKING`.


---

<!-- Source: prompts/B2.1.1-dialog-modal.md -->

# Component Name: Global Reusable Dialog System (dialog_modal.html)
# Context: CareFlow Hospital UI System 

[DESIGN PALETTE TOKENS]
- Overlay Backdrop: rgba(44, 62, 80, 0.4) (Muted Slate with 40% transparency)
- Surface Background: #FFFFFF (Pure white card)
- Brand Primary: #45AC8B (Pastel Teal for constructive confirmations)
- Brand Secondary: #556B2F (Muted Olive Green)
- System Error/Warning: #D9534F (Soft Crimson for destructive/alert actions)
- Spatial Grid: Strict 8px increments. Tailwind utility classes only.
- Transitions: Soft opacity fade (300ms ease-in-out) for the backdrop; clean scale-up (95% to 100%) for the dialog card.

[OBJECTIVE]
Generate a responsive, highly accessible global modal dialog layer. It must handle safe informative announcements (Happy path) as well as critical blocking confirmations (Non-happy/Error paths) uniformly.

---
### 1. INTERACTION STRUCTURAL LAYER
- Backdrop: A full-screen fixed overlay tracking `fixed inset-0 z-50`. Must use smooth backdrop-blur (`backdrop-blur-sm`) to cleanly obscure underlying dashboard noise without layout shifts.
- Layout: Vertically and horizontally centered card footprint (`max-w-md w-full`), structured with 24px padding (`p-6`) and clean `rounded-xl` corners.

---
### 2. HAPPY PATH STATE: INFORMATIVE / CONFIRMATION MODAL
- Context: Used when an appointment is successfully confirmed or to review simple metadata.
- Visual Elements: A soft teal accented icon background block (`bg-brand-teal/10`).
- Typography: Clear headline text (`text-brand-slate font-semibold text-lg`) with distinct spacing separating it from narrative support strings.
- Action Buttons: A primary pastel teal button (`#45AC8B`) aligned to the right-hand corner alongside a flat secondary cancellation link.

---
### 3. NON-HAPPY PATH STATE: CRITICAL WARN / DATA BLOCK MODAL
- Context: Triggered for data conflicts, series blockades (`ERR_SERIES_BLOCKED`), or safety confirmation overrides.
- Visual Elements: Container borders softly shift to low-intensity warning crimson (`border-brand-error/20`). The prominent icon badge utilizes a soft crimson alert theme.
- Action Buttons: The primary interactive button scales into an empathetic, clear warning state utilizing the soft crimson tone (`#D9534F`) to alert users to structural errors or permanent choices.


---

<!-- Source: prompts/B2.1.1-global-placeholders.md -->

# Component Name: Global Reusable State Views
# Context: CareFlow Hospital UI System 
# Ticket: B2.1.1 · Phase 2 Day 1 · Stream B

[DESIGN PALETTE TOKENS]
- Base Background: #FAFAFA (soft clinical white)
- Interactive Accent: #45AC8B (Pastel Teal)
- Clinical Branding: #556B2F (Muted Olive Green)
- Text Body: #2C3E50 (Deep slate)
- Destructive/Error text: #D9534F (Soft crimson)
- Spatial Grid: Strict 8px increments. Tailwind utility classes only.

[OBJECTIVE]
Generate three standalone, decoupled HTML/Tailwind CSS blocks to handle application states outside the happy path. Do not use generic component styles.

---
### STATE 1: LOADING SKELETON LAYER (`loading_skeleton.html`)
- Purpose: Displayed while appointment schedules or async available time slots are fetching.
- Layout: A structured 3-row grid mimicking medical card rows.
- Animation: Add a slow, soft pulsating animation utility (opacity shift 0.5 to 1.0, duration 1.5s).
- Visual Elements: Purely clean geometric layout placeholders for date badges, doctor name tags, and action links. No raw text strings.

---
### STATE 2: EMPTY DATA OVERLAY (`empty_state.html`)
- Purpose: Rendered within the dashboard when the active `bookings` collection is empty.
- Layout: Vertically centered micro-panel with generous padding (py-12).
- Micro-copy: A clean, helpful message: "No scheduled medical appointments found." 
- Call to Action: A single, distinct, pastel teal (#45AC8B) button linking to `/book` to guide users to schedule a new appointment.

---
### STATE 3: SYSTEM EXCEPTION PANEL (`error_state.html`)
- Purpose: Standard structural fallback block handling raw input errors or runtime blocks.
- Layout: Soft border layout using `#D9534F` at a low 10% opacity backdrop. 
- Elements: A prominent alert indicator badge, an error description node ("The requested schedule horizon limit was exceeded or validation parameters failed"), and an explicit "Return to Dashboard" action layout link.


---

<!-- Source: prompts/B2.3.1-backend-feature-prompts.md -->

# Prompt Trail - Fixing the Backend and UI Updates
The prompt trail goes beyond the initial spec and hardens the backend logic for better readability.

## Prompt 1: Fixing the Review Blocks & Adding the Crypto Logger

### What I'm trying to fix:
I need to update our Flask app to handle the security and concurrency issues from the code review block. I am using the new feature spec to add a locked booking system and a sequential audit trail.

### What to do:
1. **Add Pessimistic Row Locking:** Use `.with_for_update()` in SQLAlchemy for `Patient`, `Practitioner`, and `ClinicRoom` queries. This has to look for conflicts and lock rows inside an atomic transaction block so we don't get double bookings when multiple people try to click save at the same time.
2. **Crash if Env Variables are Missing:** Change `config.py` to throw an error right away if `FLASK_SECRET_KEY` or `PHI_ENCRYPTION_KEY` are not set in the environment. Delete all default fallback text strings.
3. **Clean up __init__.py:** Stop calling `db.create_all()` or running database seed code inside our main app factory. I'll handle migrations separately using Alembic.
4. **Build the Chained Audit Log Table:** Make a new `AuditLog` database model where each row calculates a SHA-256 hash using its own data and the hash of the previous row (`parent_hash`). It needs a helper method to let us check if the database chain has been messed with.
5. **Stop Catching-All and Hiding Errors:** Fix all those generic `except Exception:` loops. Make them catch actual database/SQL errors instead, log the full traceback, and raise proper exceptions. Also, scrub patient details like raw text IDs or medical tokens from the logs so they aren't visible in plain text.

---

## Prompt 2: Creating a Gated Request State & Splitting the Dashboard

### What I'm trying to fix:
The new row locking stops double bookings, but now everything gets thrown into a single ledger. Booking requests from regular unlogged-in users are dropping unverified into active slots, causing deadlocks and making it easy for someone to spam the clinic calendar.

### What to do:
1. **Default to Pending Status:** Any appointment made from the public booking form must automatically save with a status of `PENDING_VERIFICATION`. This holds the spot temporarily but hides it from the doctor's active list until the front desk looks at it.
2. **Make Booking Smart About Who is Logged In:** Check who is making the appointment:
   * If it's a random patient: status is `PENDING_VERIFICATION` and `created_by_actor_id` is null.
   * If it's a receptionist: bypass the holding queue, set status to `CONFIRMED` or `SCHEDULED`, and save `created_by_actor_id` as their user ID.
   * If it's a doctor or admin: set status to `PENDING_VERIFICATION` but keep their staff ID as the creator so the receptionist knows who requested it.
3. **Split the Single Ledger Table into Two:** Break the main dashboard up into two separate cards using Tailwind:
   * **Table 1 (Appointment Requests):** Show rows with a status of `PENDING_VERIFICATION`. Give them quick links to Confirm, Reschedule, or Cancel with a reason.
   * **Table 2 (Today's Queue):** Show rows matching today's date where the status is already confirmed or checked in (`SCHEDULED`, `CHECKED_IN`, `COMPLETED`, `BUMPED`).

---

## Prompt 3: Adding the "Requested By" Column & Tearing Down the Walk-in Card

### What I'm trying to fix:
Cleaning up the new separate dashboard layout so the receptionist can see exactly who sent over the pending triage requests, and removing redundant elements.

### What to do:
1. **Show the Requesting Person:** In the "Appointment Requests" table at the top, add a new column right before the Actions column named "REQUESTED BY".
2. **Add a Conditional Role Badge:** Inside the Jinja template loop for that new cell, look at the `created_by_actor_id`:
   * If it's `1`, show a red tag that says `Admin`.
   * If it's `3`, show a blue tag that says `Doctor`.
   * If it's empty/Null, just show a grey tag that says `Self (Patient)`.
3. **Delete the Redundant Walk-in Form:** Now that our main booking form automatically tracks roles and lets receptionists book walk-ins instantly, the separate "Register Walk-in" card layout at the top of the HTML file is completely redundant. Delete that HTML form card entirely from the dashboard view and pull out the `register_walkin_appointment` route paths from our python code to keep it clean.
