#!/usr/bin/env bash
# check-chassis-lint.sh — Enforce chassis usage patterns across services.
# Bans raw primitives that the chassis wraps (threading, hset, empty trace_id).
#
# Usage:  ./scripts/check-chassis-lint.sh [SRC_DIR]
#         SRC_DIR defaults to src/

set -euo pipefail

SRC_DIR="${1:-src/}"
FAIL=0

# ── helpers ──────────────────────────────────────────────────────────────
check() {
  local label="$1" pattern="$2"
  # grep -rn: recursive with line numbers
  # Exclude lines with '# noqa' and test files (test_*.py, *_test.py)
  hits=$(grep -rn --include='*.py' "$pattern" "$SRC_DIR" \
    | grep -v '# noqa' \
    | grep -v '/test_' \
    | grep -v '_test\.py' \
    || true)
  if [ -n "$hits" ]; then
    echo "FAIL  $label"
    echo "$hits"
    echo ""
    FAIL=1
  else
    echo "PASS  $label"
  fi
}

# ── checks ───────────────────────────────────────────────────────────────
echo "=== chassis-lint: $SRC_DIR ==="
echo ""

check "ban-raw-threading" \
  'threading\.Thread('

check "ban-raw-hset-state" \
  '\.hset.*state:story:'

check "ban-empty-trace-id" \
  'trace_id = ""'

echo ""
if [ "$FAIL" -eq 1 ]; then
  echo "RESULT: FAIL — chassis violations found"
  exit 1
else
  echo "RESULT: PASS — no chassis violations"
  exit 0
fi
