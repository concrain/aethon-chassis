"""The chassis exports the one way for each state operation a service needs."""

import aethon_chassis


def test_emit_event_exported():
    assert (
        callable(aethon_chassis.emit_event) and "emit_event" in aethon_chassis.__all__
    )
