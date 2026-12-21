"""Fixture: all 22 violations with # noqa -- linter must exit 0."""

import threading

# Category 1: State Mutation
redis_client.hset("state:story:DEV-001", "phase", "build")  # noqa
r.hset("initiative:EPIC-001", "status", "active")  # noqa
r.eval("HSET state:machine:key field val", 0)  # noqa

# Category 2: Idempotency & Dedup
r.execute_command("SETNX", "dedup:abc", 1)  # noqa
seen_ids.add(msg.message_id)  # noqa
trace_id = ""  # noqa

# Category 3: Concurrency & Deadlock
t = threading.Thread(target=lambda: None)  # noqa
r.setnx("lock:resource", 1)  # noqa
lock_order = acquire_all(sorted_keys)  # noqa

# Category 4: Redis Connections
client = redis.Redis(host="db", port=6379)  # noqa
REDIS = "redis://localhost:6379/0"  # noqa

# Category 5: Schema Validation
from jsonschema import validate as jv  # noqa

# Category 6: Transport -- RabbitMQ
import pika  # noqa

ch = conn.channel()  # noqa

# Category 7: Transport -- Redis Streams
entries = r.xread({"stream:events": "0"})  # noqa
r.xadd("stream:events", {"data": "value"})  # noqa

# Category 8: Circuit Breaking
if failure_count > threshold:
    open_circuit()  # noqa
time.sleep(delay * retry_count)  # noqa

# Category 9: Direct Sidecar Imports
from aethon_state_machine import execute_transition  # noqa

# Category 10: OTel Setup
TracerProvider()  # noqa
set_tracer_provider(None)  # noqa

# Category 11: Postgres
import psycopg  # noqa
