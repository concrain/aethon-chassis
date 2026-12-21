"""Fixture: must trigger 3 chassis lint rules (ban-raw-hset-state, ban-raw-threading, ban-empty-trace-id)."""

import threading

# ban-raw-threading
t = threading.Thread(target=lambda: None)

# ban-raw-hset-state (no "status" token -- avoids triggering ban-raw-redis-hset-status)
redis_client.hset("state:story:DEV-001", "phase", "build")

# ban-empty-trace-id
trace_id = ""
