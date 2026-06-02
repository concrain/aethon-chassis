"""Every re-exported symbol must resolve."""
import pytest

EXPECTED_EXPORTS = [
    ("aethon_chassis", "execute_transition"),
    ("aethon_chassis", "init_tracer"),
    ("aethon_chassis", "configure_logging"),
    ("aethon_chassis", "redis_from_url"),
    ("aethon_chassis", "CircuitBreaker"),
    ("aethon_chassis", "RuleRegistry"),
    ("aethon_chassis", "HeartbeatLoop"),
    ("aethon_chassis", "HeartbeatResult"),
    ("aethon_chassis", "InvokerBase"),
    ("aethon_chassis", "WorkerBase"),
    ("aethon_chassis", "WorkerVerdict"),
    ("aethon_chassis", "get_model"),
    ("aethon_chassis", "GitLabClient"),
    ("aethon_chassis", "parse_story_id"),
    ("aethon_chassis", "extract_story_id"),
    ("aethon_chassis", "story_id_from_labels"),
    ("aethon_chassis", "story_id_from_branch"),
    ("aethon_chassis", "parse_all_story_ids"),
    ("aethon_chassis", "get_service_repo"),
    ("aethon_chassis", "AsyncMessageHandler"),
    ("aethon_chassis", "DLQRequired"),
    ("aethon_chassis", "HandlerContext"),
    ("aethon_chassis", "MessageHandler"),
    ("aethon_chassis", "StreamHandler"),
    ("aethon_chassis", "idempotent_consumer"),
    ("aethon_chassis", "publish_with_trace_id"),
    ("aethon_chassis", "validate_message"),
]


@pytest.mark.parametrize("module,symbol", EXPECTED_EXPORTS)
def test_import(module, symbol):
    mod = __import__(module, fromlist=[symbol])
    assert hasattr(mod, symbol), f"{module}.{symbol} not found"
