# Testing Guidelines: The "Make It Fail" Standard

To ensure our test suite validates meaning rather than just vocabulary, all new tests must adhere to the "Make It Fail" standard.

## 1. Core Principle
An assertion that cannot fail is a decoration, not a test. **Before a task is ready, every assertion must be proven to fail under specific conditions.**

## 2. Mandatory Testing Protocol
For every new assertion or test, you must attempt to make it fail using the following four probes:

1.  **The Opposite Case**: Provide the exact opposite of the correct input. If the test passes, it is matching vocabulary, not meaning.
2.  **The Semantic Inversion**: Use an answer containing all the correct technical nouns but stating the wrong outcome (e.g., "X is performed in a transaction, but Y is left orphaned"). If this passes, your check is merely counting nouns.
3.  **The Absent Input**: Provide empty, blank, or missing input. If the test passes, the input is not actually reaching the code under test.
4.  **The Paraphrase**: Use a correct answer phrased differently from your dataset. This verifies your test is not brittle and doesn't report false regressions on valid variations.

**Reporting Requirement:** In the Merge Request, document these four cases and the observed results (e.g., "Case 1: Passed (unexpectedly) -> FAILED, Case 2: Failed (expectedly) -> PASSED"). If you cannot construct a case that fails, state this as a finding.

## 3. Organizational Strategy
- **New Functions**: Every new function must have its own dedicated test file (e.g., `app/services/new_feature.py` -> `tests/test_new_feature.py`).
- **Scope**: Avoid massive, unmaintainable test files. Keep test logic scoped to the function or class under test to facilitate easier debugging and clearer coverage analysis.
