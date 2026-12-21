"""Fixture: legitimate sidecar-internal raw primitives.

Sidecar packages implement the patterns -- they must use raw primitives.
The linter's sidecar-internal exclusion (grep -v 'sidecar/[^/]*/src/')
filters these out when the file path contains sidecar/*/src/.
Used by AC-4 test (temp dir with sidecar/fake/src/ path structure).
"""

import threading
import redis

# Raw threading -- sidecar packages may use threads internally
t = threading.Thread(target=lambda: None)

# Raw Redis -- the redis sidecar IS the wrapper
client = redis.Redis(host="db", port=6379)
client.hset("state:story:DEV-001", "phase", "build")

# Raw state eval -- state-machine package implements this
client.eval("HSET state:machine:key field val", 0)

# Direct sidecar imports -- packages import each other
from aethon_state_machine import execute_transition
from aethon.redis import redis_from_url
