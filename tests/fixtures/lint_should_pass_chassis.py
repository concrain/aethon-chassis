"""Fixture: correct chassis usage + false-positive-proof cases.

Must pass all 19 rules. Verifies that grep patterns don't fire on
legitimate code that superficially resembles violations.
"""

from aethon_chassis import (
    execute_transition,
    redis_from_url,
    publish_with_trace_id,
    CircuitBreaker,
    LeaseManager,
    StreamConsumer,
    validate,
    ConnectionConfig,
)

result = execute_transition(engine=None, event=None)
r = redis_from_url("redis://sidecar-redis:6379/0")
publish_with_trace_id(stream="events", data={}, trace_id="abc-123")
cb = CircuitBreaker(name="gitlab-api", threshold=5)
lm = LeaseManager(redis=r, namespace="locks")
sc = StreamConsumer(redis=r, stream="events", group="workers")
vr = validate(data={}, schema_name="epic-event/v1")
cc = ConnectionConfig(host="rabbit", port=5672)

# -- False-positive-proof cases --
# Rule 2 lookalike: non-state hash with "status" in a different context
config.hset("user_prefs", "status_bar", True)

# Rule 19 lookalike: import from a non-sidecar module that has "redis" in name
from myproject.redis_utils import helper

# Rule 18 lookalike: half_open is a common word outside circuit-breaking
fh = half_open_file("/tmp/data.csv")
