#!/bin/bash
# Verify check-chassis-lint.sh catches violations and passes clean code.
# Per-rule label assertions -- not just exit code or count.
set -euo pipefail

SCRIPT="$(dirname "$0")/../scripts/check-chassis-lint.sh"
FIXTURES="$(dirname "$0")/fixtures"
EXPECTED_RULES=23

assert_rule_count() {
  local out="$1" fixture="$2"
  local total
  total=$(echo "$out" | grep -cE '^(PASS|FAIL)  ' || true)
  if [ "$total" -ne "$EXPECTED_RULES" ]; then
    echo "FAIL: expected $EXPECTED_RULES rules in output for $fixture, saw $total"
    exit 1
  fi
}

echo "=== lint fixture test ==="

# -- Test 1: Original violations (3 rules fire) --
out=$(bash "$SCRIPT" "$FIXTURES/lint_should_fail.py" 2>&1 || true)
for rule in ban-raw-threading ban-raw-hset-state ban-empty-trace-id; do
  echo "$out" | grep -q "^FAIL  $rule" || {
    echo "FAIL: $rule didn't fire on lint_should_fail.py"
    exit 1
  }
done
assert_rule_count "$out" "lint_should_fail.py"
echo "PASS: lint_should_fail.py triggered all 3 expected rules"

# -- Test 2: Original clean code (all rules pass) --
out=$(bash "$SCRIPT" "$FIXTURES/lint_should_pass.py" 2>&1)
if echo "$out" | grep -q "^FAIL  "; then
  echo "FAIL: lint rejected clean code in lint_should_pass.py"
  echo "$out"
  exit 1
fi
assert_rule_count "$out" "lint_should_pass.py"
echo "PASS: lint correctly passed clean code"

# -- Test 3: Expanded violations (16 new rules fire) --
out=$(bash "$SCRIPT" "$FIXTURES/lint_should_fail_expanded.py" 2>&1 || true)
EXPANDED_RULES=(
  ban-raw-redis-hset-status
  ban-raw-redis-eval-state
  ban-adhoc-dedup
  ban-adhoc-message-id-check
  ban-adhoc-locking
  ban-adhoc-resource-ordering
  ban-raw-redis-constructor
  ban-hardcoded-redis-url
  ban-adhoc-jsonschema
  ban-raw-pika
  ban-adhoc-channel-management
  ban-raw-xread
  ban-raw-xadd
  ban-adhoc-circuit-breaker
  ban-adhoc-retry-backoff
  ban-direct-sidecar-import
)
for rule in "${EXPANDED_RULES[@]}"; do
  echo "$out" | grep -q "^FAIL  $rule" || {
    echo "FAIL: $rule didn't fire on lint_should_fail_expanded.py"
    exit 1
  }
done
assert_rule_count "$out" "lint_should_fail_expanded.py"
echo "PASS: lint_should_fail_expanded.py triggered all 16 expected rules"

# -- Test 4: Correct chassis + false-positive-proof (all pass) --
out=$(bash "$SCRIPT" "$FIXTURES/lint_should_pass_chassis.py" 2>&1)
if echo "$out" | grep -q "^FAIL  "; then
  echo "FAIL: lint rejected clean chassis code in lint_should_pass_chassis.py"
  echo "$out"
  exit 1
fi
assert_rule_count "$out" "lint_should_pass_chassis.py"
echo "PASS: lint correctly passed chassis code + false-positive-proof cases"

# -- Test 4b: OTel + Postgres violations (3 new rules fire) --
out=$(bash "$SCRIPT" "$FIXTURES/lint_should_fail_otel_psycopg.py" 2>&1 || true)
for rule in ban-raw-otel-provider ban-raw-set-provider ban-raw-psycopg; do
  echo "$out" | grep -q "^FAIL  $rule" || {
    echo "FAIL: $rule didn't fire on lint_should_fail_otel_psycopg.py"
    exit 1
  }
done
assert_rule_count "$out" "lint_should_fail_otel_psycopg.py"
echo "PASS: lint_should_fail_otel_psycopg.py triggered all 3 OTel/Postgres rules"

# -- Test 4c: Coverage self-check regression (unknown module = FAIL) --
_sc_dir=$(mktemp -d)
_ac4_dir=""
trap 'rm -rf "$_sc_dir" "$_ac4_dir"' EXIT
mkdir -p "$_sc_dir/scripts" "$_sc_dir/src/aethon_chassis"
cp "$SCRIPT" "$_sc_dir/scripts/check-chassis-lint.sh"
cp "$(dirname "$SCRIPT")/../src/aethon_chassis/__init__.py" "$_sc_dir/src/aethon_chassis/__init__.py"
echo "from aethon_fake_module import Foo" >> "$_sc_dir/src/aethon_chassis/__init__.py"
out=$(bash "$_sc_dir/scripts/check-chassis-lint.sh" "$FIXTURES/lint_should_pass.py" 2>&1 || true)
if ! echo "$out" | grep -q "coverage-self-check.*aethon_fake_module"; then
  echo "FAIL: coverage self-check did not detect uncovered aethon_fake_module"
  echo "$out"
  exit 1
fi
echo "PASS: coverage self-check detects uncovered chassis modules"

# -- Test 5: noqa exclusion (all 22 violations suppressed) --
out=$(bash "$SCRIPT" "$FIXTURES/lint_noqa.py" 2>&1)
if echo "$out" | grep -q "^FAIL  "; then
  echo "FAIL: lint failed despite # noqa on every violation in lint_noqa.py"
  echo "$out"
  exit 1
fi
assert_rule_count "$out" "lint_noqa.py"
echo "PASS: lint correctly honored # noqa on all violations"

# -- Test 6: Sidecar-internal exclusion (AC-4) --
_ac4_dir=$(mktemp -d)
trap 'rm -rf "$_ac4_dir" "$_sc_dir"' EXIT
mkdir -p "$_ac4_dir/sidecar/fake/src"
cp "$FIXTURES/lint_sidecar_internal.py" "$_ac4_dir/sidecar/fake/src/internal.py"
out=$(bash "$SCRIPT" "$_ac4_dir" 2>&1)
if echo "$out" | grep -q "^FAIL  "; then
  echo "FAIL: lint fired on sidecar-internal code (AC-4 exclusion broken)"
  echo "$out"
  exit 1
fi
echo "PASS: sidecar-internal exclusion works (AC-4)"

# -- Test 7: pixi task wiring --
cd "$(dirname "$0")/.."
if ! pixi task list 2>&1 | grep -q test-lint; then
  echo "FAIL: test-lint task not found in pixi.toml"
  exit 1
fi
echo "PASS: test-lint task exists in pixi.toml"

echo ""
echo "RESULT: all lint fixture tests passed"
