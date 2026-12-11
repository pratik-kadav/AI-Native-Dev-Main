#!/bin/bash
# Local CI script: Reports security/quality findings without modifying files
# Usage:
#   ./scripts/run_ci.sh                 # Full local CI report
#   ./scripts/run_ci.sh --security-gate # Fast CI security gate (Bandit + PHI exposure tests)

if [ "$1" = "--security-gate" ]; then
  echo "=== [CI] Starting Static Analysis Security Scan ==="
  bandit -r app/ -s B201
  BANDIT_STATUS=$?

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
fi

echo "========================================================================================"
echo "      RUNNING LOCAL CI REPORT           "
echo "========================================================================================"

if [ -d "./venv/Scripts" ]; then
  VENV_BIN="./venv/Scripts"
else
  VENV_BIN="./venv/bin"
fi

# 1. Mypy - Type Checking
echo -e "\n[1/5] Checking Types (app/)..."
$VENV_BIN/mypy --show-error-codes --check-untyped-defs --ignore-missing-imports --no-error-summary app/
MYPY_EXIT=$?

# 2. Pytest - Coverage Enforcement
echo "========================================================================================"
echo -e "\n[2/5] Checking Test Coverage (app/services/)..."
PYTHONPATH=. $VENV_BIN/pytest --cov=app/services/ --cov-fail-under=65 --quiet --disable-warnings tests/
PYTEST_EXIT=$?

# 3. Bandit - App Security
echo "========================================================================================"
echo -e "\n[3/5] Checking App Security (app/)..."
# -q: Quiet mode, only show issues. Redirect stderr to suppress header info.
$VENV_BIN/bandit -r app/ -ll 2>/dev/null
BANDIT_APP_EXIT=$?

# 4. Bandit - Test Security
echo "========================================================================================"
echo -e "\n[4/5] Checking Test Security (tests/)..."
# -q: Quiet mode, only show issues. Redirect stderr to suppress header info.
$VENV_BIN/bandit -r tests/ -s B105,B106,B101 -ll 2>/dev/null
BANDIT_TESTS_EXIT=$?

# 5. Pylint - Error Handling
echo "========================================================================================"
echo -e "\n[5/5] Checking Error Handling (app/)..."
$VENV_BIN/pylint app/
PYLINT_EXIT=$?

echo -e "\n========================================================================================"
if [ $MYPY_EXIT -ne 0 ] || [ $PYTEST_EXIT -ne 0 ] || [ $BANDIT_APP_EXIT -ne 0 ] || [ $BANDIT_TESTS_EXIT -ne 0 ] || [ $PYLINT_EXIT -ne 0 ]; then
  echo "CI Status: FAILED"
  exit 1
else
  echo "CI Status: PASSED"
  exit 0
fi

