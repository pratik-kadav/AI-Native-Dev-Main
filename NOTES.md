# TICKET - B1.1.1

- ## What Agentic Development Means to Me?
    agentic development basically means you help plan the initial architecture/steps for the development, verify the stepwise workflow and finally approve the code witing with ocassional checkups. Its fast,systematic as developer just guides the process and reviews the results.

- ## What Vibe Coding Means to Me
    vibe coding is a crude and fast process for creating exprimental ideas, prototypes which might lack proper overall structure, security, usability. It is good for simple products.

- ## Why the developer still remains accountable
    even if AI writes the code it is possible it makes mistakes, without a funtional review or testing hidden issues can go unnoticed, thus a developer is needed to understand, review and approve. When the devloper agrees that the code is actually flawless he is basically taking on the responsiblity for it.

- ## Understanding check
    **Good use of AI coding:** creating a small sample project, or development setup file is a good use of vibe coding. The risk is low, and I can quickly review the generated output before using it.
    **Bad use of AI coding :** handling authentication, credentials, or making security-sensitive changes without understanding the generated code would be malpractice.

# TICKET - B1.1.2 : AI surface comparison

**Task assigned**: to create a distinct html file, which contained a simple form with validation, then the next step was performing an automatic change to one of the validation test.

**Common Prompt**: create a simple copilot-pratice-form.html file with simple feilds:
    add validation to each feild, then update one of the feilds validation later.

## Copilot Agent Mode
- Planning: Did not provide a plan before starting work. It immediately began creating the requested file.
- Autonomy: The entire task was handled as a single operation. Both form creation and validation change were completed together.
- Intervention: Only one approval was requested. There was no pause between file creation and validation modification.
- Reviewability: While the changes were functional and easy to locate in a small file, it was harder to isolate the validation modification from the initial file creation because both were bundled together.
- Output Quality: The generated form was functional and included validation. However, some of the guidance provided were unclear and misleading.

## Copilot Inline Completion
- Planning: No plan since it provides suggestion code while typing.
- Autonomy: Suggests blocks of code based on the context from the file and helps complete the code lines after just typing 2-3 words.
- Intervention: Allowed to accept the suggestion individually, the suggestions changed with each difference in the code line.
- Reviewability: As suggestions appeared from line to line, I was able to review the code as the work progressed, making the overall review easy.
- Output Quality: The generated form was diverse and functional, with proper structure and validation, but the overall time required to generate the whole file was significanlty more.

## Gemini CLI
- Planning: Did not provide an upfront plan before starting work.
- Autonomy: Gemini created the base HTML form first and stopped after completing that step. The validation modification was performed separately.
- Intervention: Requested approval after creating the form, And another approval before modifying the validation rule. This allowed intervention between each stage of the task.
- Reviewability: The changes were easier to review because they were separated into smaller diffs. The validation update could be reviewed independently.
- Output Quality: The generated HTML form was simple but functional. Validation was implemented correctly and the guidance provided alongside the implementation was clear and accurate.

***

## **Overall comparison:** 

**One-line fix**: I would use Copilot Inline Completion for simple one line fixes because it provides fast suggestions while giving me full control of the change.

**New Endpoint / Small Feature**: I would use Copilot Agent Mode because it can coordinate related changes across files while still keeping the scope manageable.

**Cross-Cutting Refactor**: I would use Gemini CLI because its step-by-step workflow and approvals at seperate steps make larger changes easier to review and verify before proceeding.

# TICKET - B1.2.1 : Tiger question response
## TIGER Question Reflection
Asked TIGER how excessive context affects an AI agent's performance and whether adding more context can eventually reduce output quality.

**Key Takeaway:** More context is not always better. The quality and relevance of context matter more than the quantity. Excessive or irrelevant context can make it harder for the model to focus on the information that actually matters, leading to weaker outputs. The most effective approach is to provide only the context that is directly relevant to the task.

# TICKET - B1.2.2 : Context Quality Experiment

**TASK :** Implement appointment status management logic for the Hospital Appointment Management System.

## Bare Context Run

### Output Summary

- generated implementation included the required appointment statuses and basic status update functionality. the Copilot chat agent automatically went through the files, even though i didn't provide any context explicitly, it enforced the appointment lifecycle rules and allowed transitions that were not defined in the project requirements. The output was functional but relied on assumptions.

### Evaluation Against Quality Bar

| Criteria                   | Result      |
| -------------------------- | ----------- |
| Status Support             | [Pass]      |
| Transition Validation      | [Pass]      |
| Readability                | [FAIL]      |

## Rich Context Run

### Output Summary

- generated implementation followed the appointment lifecycle rules defined in the project constitution. Status transitions were validated according to the project requirements, and business rules such as preventing invalid state changes were respected. The output aligned more closely with the domain requirements because relevant project context was provided.

### Evaluation Against Quality Bar

| Criteria                   | Result      |
| -------------------------- | ----------- |
| Status Support             | [Pass]      |
| Transition Validation      | [Pass]      |
| Readability                | [Pass]      |

---

## Comparison

### Biggest Difference

The rich-context implementation followed the project's appointment lifecycle rules, also even though the bare-context implementation relied on assumptions about status management.

### What the Bare Context Missed

The bare-context output generated status update logic without considering the specific business rules of the project. Appointment Log s were visible but confusing.

### What the Rich Context Got Right

The rich-context output followed the appointment lifecycle defined in the project constitution. It correctly handled valid status transitions and provided proper visiblity for the transition logs of the appointments.

---

## Conclusion

The rich-context implementation performed simiilarly to the bare-context implementation when measured against the predefined quality bar.


# TICKET - B1.2.3 : MCP SERVERS

## Security Note

For this experiment, i used the Filesystem MCP, the connection granted access to the project repository so the agent could read existing files and use project-specific context instead of relying on assumptions.

### Accessible Data

The agent could access:

* Project source code files.
* Saved prompts.
* Project rule files.
* Notes and documentations.

### Blast Radius

MCP servers should be configured with the minimum permissions required. If granted excessive access, they could potentially expose sensitive files such as .env files or other protected project data. In healthcare-related projects, strict access controls are especially important to protect credentials and patient information.

# TICKET - B1.3.2 : WORKFLOW PLAN FINDINGS
## Issue 1: Scope Expansion Beyond The Specification
The generated plan proposes modifications to AppointmentBooking.html and multiple testing files even though specification only describes the appointment cancellation workflow and does not require integration into the booking page or creation of a full testing framework.

### Correction
Limit implementation to:
* richAppointmentStatus.js
* example-rich-appointment-status.html
Do not modify AppointmentBooking.html or create additional test infrastructure for this exercise.

### Reason
The plan introduces unnecessary files and complexity that are not required by the specification.

## Issue 2: Assumptions About Data
TThe generated plan suggested validating patients and doctors against a source of truth before allowing cancellation.

### Correction
Validation should be limited to appointment existence and allowed status transitions.

### Reason
The specification did not define a patient database, doctor database, or any external data source. Adding these checks would require introducing assumptions that are not supported by the specification.

# Ticket - B1.5.2 : DECISION FRAMEWORK
## Decision Framework for AI Output Handling
- Not every agent output requires the same response; decide whether to accept, reject, or redirect.
    - Accept when the output is correct; 
    - reject and respecify if fundamentally wrong; 
    - redirect if the task is off-track.
- The goal is to avoid unnecessary editing of flawed outputs, saving senior time and improving efficiency.
- Develop a framework with clear signals for each decision: e.g., specific cues indicating acceptance, rejection, or need to redirect.
- Rejection is often cheaper than editing extensive incorrect outputs.

# Ticket : B1.6.1 TOOLS GUIDE AND EXPERIENCE
## Summary: 
After using each tools over the week, with different scenario's and tasks producing varying results, prepared a comprehensive guide explain the tools effectiveness according to general situations. 
## Results & Reflections:
Got a clear idea of the each Tool's pros & cons, helping the future development using these tools ensuring correct results.

# TICKET - B1.6.2 : Supervised Delegation
**Task assigned**: Create a Flask + Jinja2 Hospital Home Page and an Advanced Booking Engine utilizing global in-memory Python dictionaries instead of a physical database.
## Scope update
To ensure maximum code quality, the scope was scaled down mid-run to focus entirely on making the home dashboard and core booking validation rock-solid. Cancellation and rescheduling modules were deferred to a future ticket.
## Intervention Logs
* **Package Failure Interception:** Caught an unhandled `ModuleNotFoundError: No module named 'flask'` because the agent was blocked from auto-installing packages. Manually ran `pip install flask` inside the isolated `pyenv` path to prevent workspace environment corruption.
* **Server Lifecycle Correction:** Fixed a silent crash where the application script closed instantly upon boot. Injected an explicit `if __name__ == "__main__":` block to keep the web socket listening and active.
* **Port Collision Rerouting:** Overrode an `Address already in use` error caused by a background zombie process blocking Port 5000. Forced the application to run cleanly on Port `5001` via the terminal executor to avoid debugging downtime.
* **Template Logic Fix:** Diagnosed an unhandled `500 Internal Server Error` by enabling `--debug` tracking. Fixed an empty, unclosed Jinja2 loop structure left behind by the agent inside `templates/index.html`.
## Key Takeaway
Delegating tasks to an agent requires strict, upfront stop checkpoints rather than letting the tool run on autopilot. Agents treat reversible template adjustments and irreversible environment changes with identical confidence, making human oversight mandatory.

# TICKET - B1.6.3 : Drift Analysis
*   **Continuous Supervision is Mandatory:** I learned that long-leash delegation is only safe if you monitor the agent continuously. Waiting until the end to inspect a large, completed result combines the worst of both worlds: fast agentic speed with unvetted vibe-coding accountability.
*   **Drift Shows in Vocabulary First:** The biggest takeaway is that agent drift announces itself in language before it shows in code. The moment the agent introduces a concept you never named or restates the goal using unvetted vocabulary (like fracturing a singular table into three sub-categories), the drift has already occurred.
*   **Helpfulness is Still Drift:** I realized that scope creep in an agent often looks like artificial generosity. Adding an unrequested cosmetic asset (like generating a custom text logo avatar) feels helpful, but it ultimately creates a redundant code surface area that nobody owns or requested.

# TICKET - B1.9.1 : Characteristic security failures
## Class 1: Hardcoded Secrets
* Problem: Pasting API keys, secrets, or tokens directly into code strings.
* Danger: Anyone viewing the Git history or public scrapers can steal them.
* Analogy: Taping your house key right to the front door.
* Fix: Fetch them dynamically from server configuration environment variables (os.environ).

## Class 2: Skipped Input Validation
* Problem: Relying solely on client frontend forms without checking inputs server-side.
* Danger: Attackers bypass the UI via Postman to send negative numbers or huge values.
* Analogy: A bouncer letting people inside a club without checking identity cards.
* Fix: Hard-clamp logical ranges directly at the backend gate handler level.

## Class 3: SQL Injection
* Problem: Building data query commands using raw variable string interpolation.
* Danger: Attackers type database operations into text inputs to run custom commands.
* Analogy: Ordering a custom birthday cake that tells the baker to delete recipes.
* Fix: Parameterization via query placeholders to process input strictly as text data.

## Class 4: Object Over-Exposure (Data Leaks)
* Problem: Returning a complete raw database row/dictionary payload to the endpoint.
* Danger: Hidden data fields ride along in background network calls, viewable via F12.
* Analogy: Handing a customer the store ledger book to check a single price.
* Fix: Data minimization by explicitly whitelisting safe public response parameters.

# TICKET - B1.9.2 : Security Audit & CI Guard Gate
- **The Shift from Automated to Manual Review:** I learned that automated tools like Bandit are only good at spotting signatures (like hardcoded keys or broad exceptions). They are completely blind to business logic context. A manual audit pass is the only way to catch missing security checks on API endpoints.
- **Why Generic Exceptions Are Dangerous:** Leaving except Exception: continue blocks inside data loops means the app silently throws away broken database records. It passes automated linting checks but leaves you completely blind when data mysteriously disappears because there are no logs to trace.
- **The Importance of Type Clamping:** Scanners miss raw type conversions like int(request.form.get('weeks')). Manually auditing this helped me realize that a user typing random text into a numbers box would instantly crash the background thread, proving the need for hard server-side safeguards.
- **Proving the CI Gate Actually Works:** Wiring Bandit into a local shell script (run_ci_security_gate.sh) gives us a defensive line. But a gate is useless unless it is tested. Intentionally planting a dangerous f-string query and watching the pipeline instantly break proved that our automated standards gate actively works.

