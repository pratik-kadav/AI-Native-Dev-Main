#!/bin/bash
# CI Security Gate Pipeline Script

echo "=== [CI] Starting Static Analysis Security Scan ==="

# 1. Run Bandit on the modular app package
bandit -r app/ -s B201
BANDIT_STATUS=$?

# 2. Run Security Tests (e.g. PHI exposure check)
echo "=== [CI] Running Security Regression Tests ==="
export PYTHONPATH=.
pytest tests/test_phi_exposure.py
TEST_STATUS=$?

if [ $BANDIT_STATUS -ne 0 ] || [ $TEST_STATUS -ne 0 ]; then
    echo "[CI] GATE FAILURE: Security vulnerabilities or regressions detected. Halting build!"
    exit 1
else
    echo "[CI] GATE PASS: No unmanaged security vulnerabilities or regressions found."
    exit 0
fi

