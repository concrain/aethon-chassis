"""Fixture: must pass all 19 chassis lint rules -- clean chassis usage only."""

from aethon_chassis import execute_transition, publish_with_trace_id

result = execute_transition(engine=None, event=None)
publish_with_trace_id(stream="events", data={}, trace_id="abc-123")
