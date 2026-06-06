#!/bin/bash
# Verify check-chassis-lint.sh catches violations and passes clean code.
set -euo pipefail

SCRIPT="$(dirname "$0")/../scripts/check-chassis-lint.sh"
FIXTURES="$(dirname "$0")/fixtures"

echo "=== lint fixture test ==="

# Should catch violations
if "$SCRIPT" "$FIXTURES/lint_should_fail.py" >/dev/null 2>&1; then
    echo "FAIL: lint did not catch violations in lint_should_fail.py"
    exit 1
fi
echo "PASS: lint correctly caught violations"

# Should pass clean code
if ! "$SCRIPT" "$FIXTURES/lint_should_pass.py" >/dev/null 2>&1; then
    echo "FAIL: lint rejected clean code in lint_should_pass.py"
    exit 1
fi
echo "PASS: lint correctly passed clean code"

echo ""
echo "RESULT: all lint fixture tests passed"
