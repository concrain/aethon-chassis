"""Fixture: must pass all 3 chassis lint rules."""
from aethon_chassis import execute_transition, publish_with_trace_id

# Clean usage — no raw primitives
result = execute_transition(engine=None, event=None)
publish_with_trace_id(stream="events", data={}, trace_id="abc-123")

# noqa exclusion — lint should skip these
import threading
t = threading.Thread(target=lambda: None)  # noqa
