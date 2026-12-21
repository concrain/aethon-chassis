"""Fixture: must trigger all 16 expanded chassis lint rules.

Does NOT trigger the 3 original rules (ban-raw-hset-state, ban-raw-threading,
ban-empty-trace-id) -- those are tested by lint_should_fail.py.

For rules with >2 alternation branches (rules 4, 8, 10, 14, 16, 18, 19),
one fixture line per branch verifies each ERE alternation arm matches.
"""

# -- ban-raw-redis-hset-status --
r.hset("initiative:EPIC-001", "status", "active")

# -- ban-raw-redis-eval-state --
r.eval("HSET state:machine:key field val", 0)

# -- ban-adhoc-dedup (3 branches) --
r.execute_command("SETNX", "dedup:abc", 1)
r.execute_command("SETNX", "idempotent:xyz", 1)
r.setnx("seen:msg-123", 1)

# -- ban-adhoc-message-id-check --
seen_ids.add(msg.message_id)

# -- ban-adhoc-locking (4 branches) --
r.setnx("lock:resource", 1)
r.set("lock:mutex", 1, nx=True)
r.execute_command("SETNX", "lock:job", owner_id)
result = acquire_lock_redis(key, timeout=30)

# -- ban-adhoc-resource-ordering --
lock_order = acquire_all(sorted_keys)

# -- ban-raw-redis-constructor (4 branches) --
client = redis.Redis(host="db", port=6379)
client = redis.StrictRedis(host="db")
pool = aioredis.create_pool("redis://db")
client = redis.asyncio.Redis(host="db")

# -- ban-hardcoded-redis-url --
REDIS = "redis://localhost:6379/0"

# -- ban-adhoc-jsonschema --
from jsonschema import validate as jv

# -- ban-raw-pika (4 branches) --
import pika
from pika import BasicProperties

conn = pika.BlockingConnection(params)
params = pika.ConnectionParameters(host="rabbit")

# -- ban-adhoc-channel-management --
ch = conn.channel()

# -- ban-raw-xread (4 branches) --
entries = r.xread({"stream:events": "0"})
entries = r.xreadgroup("grp", "c1", {"stream:events": ">"})
r.execute_command("XREAD", "COUNT", 10, "STREAMS", "s", "0")
r.execute_command("XREADGROUP", "GROUP", "g", "c", "STREAMS", "s", ">")

# -- ban-raw-xadd --
r.xadd("stream:events", {"data": "value"})

# -- ban-adhoc-circuit-breaker (4 branches) --
if failure_count > threshold:
    open_circuit()
if consecutive_failures > 3:
    fail_open = True
if circuit_state == "open":
    return cached
status = "half.open"

# -- ban-adhoc-retry-backoff --
time.sleep(delay * retry_count)

# -- ban-direct-sidecar-import (14 branches -- flat namespace) --
from aethon_state_machine import execute_transition
from aethon_rule_registry import RuleRegistry
from aethon_idempotent_consumer import idempotent_consumer
from aethon_idempotent_producer import publish_with_trace_id
from aethon_template_pattern import TemplateMethod
from aethon_schema_validator import validate
from aethon_deadlock import LeaseManager
from aethon_schema_driven_postgres import PoolManager

# -- ban-direct-sidecar-import (14 branches -- dotted namespace) --
from aethon.otel import init_telemetry
from aethon.redis import redis_from_url
from aethon.rabbitmq import ConnectionConfig
from aethon.stream_consumer import StreamConsumer
from aethon.circuit_breaker import CircuitBreaker
from aethon.heartbeat import HeartbeatLoop
