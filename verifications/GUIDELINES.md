# Verification Guidelines: Running vs. Reading and Artifact Integrity

These guidelines ensure that our verification processes are grounded in empirical evidence and that our documentation remains synchronized with the codebase.

## 1. Running is Not Evaluation
Executing a process is not the same as evaluating its output. 

- **Observe, Don't Just Execute**: When a process completes, inspect the actual output. 
- **Explain Movement**: When a metric moves, identify the specific case that caused the change before documenting it. If a metric does not move, confirm that it was capable of moving.
- **Metric vs. Truth**: When comparing configurations, manually verify that the higher-scoring configuration is objectively better. Metrics and truth often diverge; the gap between them is the subject of analysis.
- **Evidence-Based Reporting**: If a document contains the word "verification", it must be followed by **what you observed**, not what you expected to observe.

## 2. Artifact Integrity (Avoid Staleness)
If you change code that generates an artifact (a file, score, document, or prompt), all related descriptions are considered stale until verified or regenerated.

**Before declaring a task ready, you must:**
1.  **Map Impact**: List every artifact whose meaning your code changes touch (documents, prompt files, baselines, result tables, MR descriptions).
2.  **Verify Claims**: Open each artifact and check its claims against the new code.
    - If it describes a mechanism, confirm the mechanism still exists in the code.
    - If it states a number, open the file where that number originated to verify it is correct.
3.  **Handle Measurement Changes**: If you change how something is measured, regenerate the baseline under the new measurement. Document that this regeneration occurred. A before-and-after comparison taken across a change to the measuring instrument measures the instrument, not the feature.
4.  **Traceability**: Every number in a document must have a corresponding file in the repository behind it, and that file must be committed on the current branch.
