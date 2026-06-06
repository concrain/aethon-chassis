"""Fixture: must trigger all 3 chassis lint rules."""
import threading

# Ban 1: raw threading
t = threading.Thread(target=lambda: None)

# Ban 2: raw hset on state keys
redis_client.hset("state:story:DEV-001", "status", "in_progress")

# Ban 3: empty trace_id
trace_id = ""
