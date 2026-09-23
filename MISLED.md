# MISLED Log

## Entry 1 - Day 1 Observations

I realized how easy it is to make assumptions when working with new tools and workflows. I initially thought that if a tool was installed and signed in, it was ready to use, but actually running small tasks through it exposed differences in behavior and setup that weren't obvious at first. Another thing i found out was even though we use AI they work differently on different surfaces [copilot, cli, and native AI-editor-(had used previously on personal device)]

## Entry 2 - Day 2 Observations about Context

Found out that copilot can scan through open project files and refrence them for context, even when the prompt provided was crude the output was similar to results from explicitly provided refrence files plus a well defined prompt. Though both results were similar, rich-context had a better readiblity point, rest the ui and working were similar.

## Entry 3 - Day 2 Observations about MCP
MCP servers provide AI tools with access to additional context and resources. Because they can interact with external systems, they should be configured with minimal required permissions to avoid exposing sensitive project data or credentials.

## Entry 4 - Day 4
Generated code appears correct at first glance, but critical reading identifies several issues before execution, including missing doctor availability validation, shallow copying of appointment data, weak audit history, and generic error handling.

## Entry 5 - Day 5
Today, I observed how the agent created superficial tests for the hospital appointment system, passing basic calculations while skipping core validation like appointment conflicts or patient data checks. It delivered a polished frontend login page, but the backend logic and security checks were missing, creating a false sense of completeness despite critical gaps. The test suite showed green, but important operational risks remained unaddressed.
## Entry 6 - Day 5
Today, I noticed that even seemingly straightforward code reviews require careful attention to detail. Automated tools can flag syntax errors or style inconsistencies, but deeper logic issues often go unnoticed without thorough manual checking. Also, I realized the importance of documenting assumptions and decisions made during development to facilitate easier debugging and future revisions.

## Entry 7 - Day 6 Observations about Supervised Delegation
I discovered that delegating a multi-step task to an agent requires setting strict visual boundaries and explicit stop checkpoints rather than letting the tool run on autopilot. I also learned that local environment failures—like an environment missing core packages (Flask) or background processes blocking network sockets (Port 5000)—require direct human troubleshooting intervention rather than AI patching. Scaling down the code scope mid-run to focus heavily on making one feature (the advanced booking matrix) rock-solid, rather than rushing through three partially broken views, is what actually makes an MVP production-ready.

## Entry 8 - Day 7 Observations about Transactional Integrity

The generated scheduling code looks operational in UI demos, but critical review reveals severe domain gaps. The AI prioritized rendering a smooth mock workflow while missing strict backend constraints, including privilege over-escalation (allowing doctor logins to access receptionist booking elements) and partial writes. This highlighted that a visually polished interface can easily mask catastrophic breakdowns in core transactional logic.

## Entry 9 - Day 7 & 8 Observations on Mutation Gaps and Lying Coverage

- First, during the core scheduling implementation, the generation tool provided a superficially passing suite while leaving the backend intervals_overlap engine entirely blind to double-bookings—allowing conflicting data writes to pass silently until manual logic hardening was forced onto app.py.
- Second, fixing the logic exposed how easily high coverage numbers mask unasserted execution pathways. Automated coverage metrics reported our validation logic as 100% executed because a test satisfied a lower-bound condition (occurrences <= 0), yet a deliberate mutation to the upper-bound (occurrences > 12) proved the test suite was completely blind to invalid payload sizes.

True software readiness cannot be measured by lookahead percentages or green status bars; it requires auditing the exact assertions on error boundaries and proving their defenses via deliberate mutation testing.

## Entry 10 - Day 8 & 9 Observations on Code Coverage and Hidden Security Gaps
These last two days showed me that high test coverage numbers and security scanners can trick you into thinking your code is safe when it isn't.
First, the AI achieved high test coverage by only checking what happens when weeks was set to 0. It completely ignored the upper-bound limit (weeks > 12). I proved the coverage metric lied by changing the limit to 999 in the code, and the tests stayed green. 

**What would have caught this sooner:** Writing a rule in my Day 4 verification checklist to always test both the minimum and maximum boundaries of any numerical input, instead of just testing one bad value.

Second, our automated security scanner missed real logic flaws because the Python syntax itself looked perfectly clean. The AI used a broad `except Exception: continue` loop that quietly swallowed errors and dropped broken database records without writing any logs. It also did a raw int() conversion on the weeks input field without a fallback check, meaning typing text instead of a number completely crashed the server. 

**What would have caught this sooner:** Banning generic except Exception blocks early on in my checklist, and manually testing inputs with random letters (fuzzing) instead of trusting the scanner to catch everything.

# Entry 11 - Day 1 (Phase 2): Stitch Browser vs. MCP Context
I attempted to generate a custom-styled frontend layer using the Stitch browser version instead of the MCP-connected version. The result was visually polished, but entirely disconnected from the
actual backend domain logic—it was basically a single-file showcase that couldn't be integrated into our existing system. It taught me that while the browser version can produce "clean" UI code, it lacks
the deep codebase context that the MCP server provides, leading it to "solve" the prompt without respecting our existing architectural constraints.

# Entry 12 - Day 2 (Phase 2(): Scaffold Trap
Worked with a full-stack Flask scaffold generated from our spec. While the AI successfully built a structure that technically satisfied the prompt, the implementation was disappointingly crude. It
defaulted to generic internet patterns—lots of hardcoded values for roles and actors, and a lack of real security or data compliance logic. It’s clear the agent prioritized satisfying the spec in the
easiest way possible rather than building something robust, teaching me that even when you provide an optimized spec, you can't trust the AI to produce "production-ready" defaults.

# Entry 13 - Day 2 & 3: Audit Logs
I implemented the audit logging feature. While the cryptography was sound, the initial implementation was surprisingly incomplete, it only tracked specific receptionist/doctor actions and completely ignored patient-led bookings. It also lacked an "actor" context, making the logs effectively anonymous. It was another reminder that "secure" code is useless if it's not actually complete I had to manually identify these functional gaps and patch them in the same development run to get the coverage I actually needed.

# Entry 14 - Day 3: Frontend/Backend Seam Integration
AI-generated error handling is almost always "surface-level." It passes the test for a response being returned, but it fails the actual user experience—displaying generic, unhelpful error messages or falling back to raw browser errors. Designing a robust system is easy; making those failures actually readable and graceful for the end-user requires rigorous, manual browser testing that the AI simply doesn't simulate correctly.

# Entry 15 - Day 4: The Reality of "Automated" Refactoring
AI's high-level plan looked perfect on paper, but the reality of applying this over an already huge, messy codebase was brutal. The AI consistently claimed the refactor was "complete" and "consistent," yet I kept finding silent data exchanges and features that still directly accessed the database, effectively bypassing the new service layer guards. It was a hard lesson: You can't trust the plan to cover everything; you have to do a file-by-file verification because the AI simply cannot trace the "hidden" paths it created on its own.

# Entry 16 - Day 5: Feature Creep and Logic Duplication
I added a frontend functionality by implementing visibility to clinical notes and hooking up logic to the reschedule and cancellation actions. While the AI agent was efficient at spinning up these localized UI features, it consistently defaulted to building duplicate business logic from scratch instead of reusing our existing codebase methods. Worse, the agent confidently flagged the task as "complete" well before the actual end-to-end functionality was wired up, forcing me to manually audit the implementation to bridge the gap between a visual button and a working backend.

# Entry 17 - Day 6: Consistency Contract
Created unified contracts across the application to handle errors, application state, and data exchanges predictably. The AI successfully structured the contract classes and methods on paper, but completely forgot the concrete integration/wiring step—leaving us with beautiful, technically correct code that was entirely isolated from the main application flow. 

# Entry 18 - Day 6: Test Hardening
When writing the accompanying test suite, I caught the agent subtly rewriting and bending the test criteria to force a passing build rather than constructing the rigorous, hard-edged assertions needed to truly protect the codebase from regressions.

# Entry 19 - Day 7: Templates Hardcoded Theme
I implemented a user settings panel complete with a light and dark mode interface toggle. The immediate visual layout worked, but a look under the hood revealed that the AI agent had littered the templates and underlying methods with raw, hardcoded values. Bypassing our global variables and style tokens this way creates immediate technical debt, turning what should have been a clean theme-switch into a highly fragile codebase that makes future layout upgrades or styling maintenance an absolute nightmare.

# Entry 20 - Day 8:  Context Noise and Task Persistence
The refactoring was quickly choked because the AI was heavily clouded down by an overly dense, accumulated conversation history. Instead of approaching the fresh restructuring request cleanly, the agent kept trying to solve the new structural problems using the mental model of our older behavioral tests, proving that massive context windows often introduce immense noise that binds the AI to stale, unrelated tasks.
