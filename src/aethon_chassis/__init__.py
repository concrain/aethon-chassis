"""
aethon-chassis: One install, all cross-cutting concerns.

    from aethon_chassis import (
        execute_transition,
        init_telemetry, shutdown_telemetry,
        redis_from_url,
        ConnectionConfig, create_connection, create_channel,
        ResilientConnection, AsyncResilientConnection,
        create_async_channel, healthcheck, async_healthcheck, HealthResult,
        CircuitBreaker,
        parse_story_id, extract_story_id, story_id_from_labels,
        story_id_from_branch, parse_all_story_ids, get_service_repo,
        HeartbeatLoop, HeartbeatResult,
        InvokerBase, WorkerBase, WorkerVerdict, get_model,
        GitLabClient,
        RuleRegistry,
        AsyncMessageHandler,
        MessageHandler, StreamHandler, HandlerContext, DLQRequired,
        idempotent_consumer,
        publish_with_trace_id, validate_message,
    )

Packages not yet wired (added by future handoffs):
    - aethon-schema-validator (HANDOFF-16)
    - aethon-stream-consumer (HANDOFF-15)
    - aethon-template-pattern (HANDOFF-17)
"""
__version__ = "0.3.0"

# --- State mutation (flat namespace: aethon_state_machine) ---
from aethon_state_machine import execute_transition

# --- Observability (namespace: aethon.otel) ---
from aethon.otel import init_telemetry, shutdown_telemetry

# --- Infrastructure (namespace: aethon.redis) ---
from aethon.redis import redis_from_url

# --- Transport (namespace: aethon.rabbitmq) ---
from aethon.rabbitmq import (
    AsyncResilientConnection,
    ConnectionConfig,
    HealthResult,
    ResilientConnection,
    async_healthcheck,
    create_async_channel,
    create_channel,
    create_connection,
    healthcheck,
)

# --- Resilience (namespace: aethon.circuit_breaker) ---
from aethon.circuit_breaker import CircuitBreaker

# --- Event state (namespace: aethon.event_state) ---
from aethon.event_state import (
    extract_story_id,
    get_service_repo,
    parse_all_story_ids,
    parse_story_id,
    story_id_from_branch,
    story_id_from_labels,
)

# --- Agent protocol (namespace: aethon.agent_protocol) ---
from aethon.agent_protocol import InvokerBase, WorkerBase, WorkerVerdict, get_model

# --- Heartbeat (namespace: aethon.heartbeat) ---
from aethon.heartbeat import HeartbeatLoop, HeartbeatResult

# --- Rule registry (flat namespace: aethon_rule_registry) ---
from aethon_rule_registry import RuleRegistry

# --- GitLab (namespace: aethon.gitlab_client) ---
from aethon.gitlab_client import GitLabClient

# --- Idempotency (flat namespace: aethon_idempotent_*) ---
from aethon_idempotent_consumer import (
    AsyncMessageHandler,
    DLQRequired,
    HandlerContext,
    MessageHandler,
    StreamHandler,
    idempotent_consumer,
)
from aethon_idempotent_producer import publish_with_trace_id, validate_message

__all__ = [
    "execute_transition",
    "init_telemetry", "shutdown_telemetry",
    "redis_from_url",
    "ConnectionConfig", "create_connection", "create_channel",
    "ResilientConnection", "AsyncResilientConnection",
    "create_async_channel", "healthcheck", "async_healthcheck", "HealthResult",
    "CircuitBreaker",
    "extract_story_id", "get_service_repo", "parse_all_story_ids",
    "parse_story_id", "story_id_from_branch", "story_id_from_labels",
    "InvokerBase", "WorkerBase", "WorkerVerdict", "get_model",
    "HeartbeatLoop", "HeartbeatResult",
    "RuleRegistry",
    "GitLabClient",
    "AsyncMessageHandler",
    "DLQRequired",
    "HandlerContext",
    "MessageHandler",
    "StreamHandler",
    "idempotent_consumer",
    "publish_with_trace_id",
    "validate_message",
]
