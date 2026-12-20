#!/usr/bin/env bash
# check-chassis-lint.sh -- Enforce chassis usage patterns across services.
# Bans raw primitives that the chassis wraps. Services should import from
# aethon_chassis, not from individual sidecar packages.
#
# Usage:  ./scripts/check-chassis-lint.sh [SRC_DIR]
#         SRC_DIR defaults to src/

set -euo pipefail

SRC_DIR="${1:-src/}"
FAIL_COUNT=0

# -- helpers --
section() {
  echo ""
  echo "--- $1 ---"
}

check() {
  local label="$1" pattern="$2" use_instead="$3"
  hits=$(grep -Ern --include='*.py' "$pattern" "$SRC_DIR" \
    | grep -v '# noqa' \
    | grep -v '/test_' \
    | grep -v '_test\.py' \
    | grep -v 'sidecar/[^/]*/src/' \
    || true)
  if [ -n "$hits" ]; then
    echo "FAIL  $label"
    echo "$hits" | sed 's/^/  /'
    echo "  -> Use: $use_instead"
    echo ""
    FAIL_COUNT=$((FAIL_COUNT + 1))
  else
    echo "PASS  $label"
  fi
}

# -- checks --
echo "=== chassis-lint: $SRC_DIR ==="

section "State Mutation"

check "ban-raw-hset-state" \
  '\.hset.*state:' \
  "execute_transition() from aethon_chassis"

check "ban-raw-redis-hset-status" \
  '\.hset.*(state:story:|initiative:|epic:).*status' \
  "execute_transition() -- CAS Lua script IS the unique constraint"

check "ban-raw-redis-eval-state" \
  '\.eval.*HSET.*state' \
  "execute_transition() -- don't hand-roll Lua for state mutation"

section "Idempotency & Dedup"

check "ban-adhoc-dedup" \
  'SETNX.*dedup|SETNX.*idempoten|\.setnx.*seen' \
  "idempotent_consumer / publish_with_trace_id from aethon_chassis"

check "ban-adhoc-message-id-check" \
  'message_id.*already|if.*message_id.*in|seen_ids.*add' \
  "idempotent_consumer from aethon_chassis -- transport-agnostic dedup"

check "ban-empty-trace-id" \
  'trace_id = ""' \
  "publish_with_trace_id from aethon_chassis -- generates if absent"

section "Concurrency & Deadlock"

check "ban-raw-threading" \
  'threading\.Thread\(' \
  "chassis concurrency patterns (or # noqa with justification)"

check "ban-adhoc-locking" \
  '\.setnx.*lock|\.set.*lock.*nx|SETNX.*lock|acquire.*lock.*redis' \
  "LeaseManager / AsyncLeaseManager from aethon_chassis"

check "ban-adhoc-resource-ordering" \
  'lock.*order.*acqui|sorted.*resource.*lock|resource.*order.*lock' \
  "ResourceOrder from aethon_chassis -- Coffman condition 4 prevention"

section "Redis Connections"

check "ban-raw-redis-constructor" \
  'redis\.Redis\(|redis\.StrictRedis\(|aioredis\.|redis\.asyncio\.Redis\(' \
  "redis_from_url() / redis_from_url_async() from aethon_chassis"

check "ban-hardcoded-redis-url" \
  'localhost:6379|redis://127\.0\.0\.1|redis://localhost' \
  'canonical topology via env var or canonical.yaml'

section "Schema Validation"

check "ban-adhoc-jsonschema" \
  'jsonschema\.validate\(|from jsonschema import' \
  "validate() / load_schema() from aethon_chassis"

section "Transport -- RabbitMQ"

check "ban-raw-pika" \
  'import pika|from pika import|pika\.BlockingConnection\(|pika\.ConnectionParameters' \
  "ConnectionConfig / create_connection / ResilientConnection from aethon_chassis"

check "ban-adhoc-channel-management" \
  '\.channel\(' \
  "create_channel() / create_async_channel() from aethon_chassis"

section "Transport -- Redis Streams"

check "ban-raw-xread" \
  '\.xread\(|\.xreadgroup\(|XREAD|XREADGROUP' \
  "StreamConsumer / ConsumerConfig from aethon_chassis"

check "ban-raw-xadd" \
  '\.xadd\(' \
  "publish_with_trace_id from aethon_chassis"

section "Circuit Breaking"

check "ban-adhoc-circuit-breaker" \
  'failure_count.*threshold|consecutive.*fail.*open|circuit.*state.*open|half\.open' \
  "CircuitBreaker from aethon_chassis"

check "ban-adhoc-retry-backoff" \
  'sleep.*retry|backoff.*retry|retry.*sleep|exponential.*backoff' \
  "CircuitBreaker with retry policy from aethon_chassis"

section "Direct Sidecar Imports"

check "ban-direct-sidecar-import" \
  'from aethon_state_machine import|from aethon_rule_registry import|from aethon_idempotent_consumer import|from aethon_idempotent_producer import|from aethon_template_pattern import|from aethon_schema_validator import|from aethon_deadlock import|from aethon_schema_driven_postgres import|from aethon_resilience import|from aethon\.otel import|from aethon\.redis import|from aethon\.redis\.ops import|from aethon\.rabbitmq import|from aethon\.stream_consumer import|from aethon\.circuit_breaker import|from aethon\.heartbeat import' \
  "from aethon_chassis import ... -- chassis IS the public API"

section "OTel Setup"

check "ban-raw-otel-provider" \
  'TracerProvider\(|MeterProvider\(' \
  "init_telemetry() from aethon_chassis -- configures providers"

check "ban-raw-set-provider" \
  'set_tracer_provider\(|set_meter_provider\(' \
  "init_telemetry() from aethon_chassis -- sets providers"

section "Postgres"

check "ban-raw-psycopg" \
  'import psycopg([^2]|$)|from psycopg import|psycopg\.connect\(' \
  "PoolManager / startup() / migrate() from aethon_chassis"

section "Coverage Self-Check"

_USAGE_COVERED=(
  aethon_state_machine aethon.otel aethon.redis aethon.rabbitmq
  aethon.stream_consumer aethon.circuit_breaker aethon_idempotent_consumer
  aethon_idempotent_producer aethon_schema_validator aethon_deadlock
  aethon_schema_driven_postgres
)

# Import-ban only — usage-pattern rules can't work for these:
#   aethon_template_pattern: setup/execute/teardown is structural; grep can't detect misuse
#   aethon.heartbeat: ad-hoc periodic loops are legitimate in non-heartbeat contexts
#   aethon_rule_registry: domain-specific rule matching has no generic grep signal
#   aethon_resilience: retry/bulkhead/timeout are structural; grep can't detect misuse
_IMPORT_BAN_ONLY=(
  aethon_template_pattern aethon.heartbeat aethon_rule_registry
  aethon_resilience aethon.redis.ops
  aethon_chassis.health aethon_chassis.health_server
  aethon_chassis.command aethon_chassis.suppress aethon_chassis.traced aethon_chassis.waterfall
)

CHASSIS_INIT="$(dirname "$0")/../src/aethon_chassis/__init__.py"
if [ ! -f "$CHASSIS_INIT" ]; then
  echo "FAIL  coverage-self-check: cannot find $CHASSIS_INIT"
  FAIL_COUNT=$((FAIL_COUNT + 1))
else
  _all_covered=("${_USAGE_COVERED[@]}" "${_IMPORT_BAN_ONLY[@]}")
  _uncovered=0
  while IFS= read -r mod; do
    found=0
    for c in "${_all_covered[@]}"; do
      [ "$c" = "$mod" ] && found=1 && break
    done
    if [ "$found" -eq 0 ]; then
      echo "FAIL  coverage-self-check: module '$mod' re-exported by chassis but has no lint coverage"
      _uncovered=$((_uncovered + 1))
    fi
  done < <(sed -n 's/^from \(aethon[a-z_.]*\) import.*/\1/p' "$CHASSIS_INIT" | sort -u)
  if [ "$_uncovered" -gt 0 ]; then
    FAIL_COUNT=$((FAIL_COUNT + _uncovered))
  else
    echo "PASS  coverage-self-check: all ${#_all_covered[@]} chassis modules have declared lint coverage"
  fi
fi

echo ""
if [ "$FAIL_COUNT" -gt 0 ]; then
  echo "RESULT: FAIL -- $FAIL_COUNT chassis violation(s) found"
  exit 1
else
  echo "RESULT: PASS -- no chassis violations"
  exit 0
fi
