"""
aethon-chassis: One install, all cross-cutting concerns.

    from aethon_chassis import (
        # State mutation (schema-driven)
        execute_transition, StateMachineEngine, SchemaValidationError,
        # Observability
        init_telemetry, shutdown_telemetry,
        # Infrastructure
        redis_from_url,
        # Transport
        ConnectionConfig, create_connection, create_channel,
        ResilientConnection, AsyncResilientConnection,
        create_async_channel, healthcheck, async_healthcheck, HealthResult,
        reconnectable_exceptions,
        # Resilience
        CircuitBreaker,
        # Heartbeat
        HeartbeatLoop, HeartbeatResult,
        # Rules
        RuleRegistry,
        # Idempotent consumer
        idempotent_consumer, HandlerContext, MessageHandler, StreamHandler,
        AsyncMessageHandler, DLQRequired,
        # Idempotent producer
        publish_with_trace_id, validate_message,
    )

Packages not yet wired (added by future handoffs):
    - aethon-schema-validator (HANDOFF-16)
    - aethon-stream-consumer (HANDOFF-15)
    - aethon-template-pattern (HANDOFF-17)

Removed from chassis (pipeline-specific, not sidecar):
    - aethon-event-state — story parsing is pipeline domain
    - aethon-agent-protocol — pipeline agent model
    - aethon-gitlab — pipeline GitLab integration
"""
__version__ = "0.4.0"

# --- State mutation (flat namespace: aethon_state_machine) ---
from aethon_state_machine import execute_transition, StateMachineEngine, SchemaValidationError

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
    reconnectable_exceptions,
)

# --- Resilience (namespace: aethon.circuit_breaker) ---
from aethon.circuit_breaker import CircuitBreaker


# --- Heartbeat (namespace: aethon.heartbeat) ---
from aethon.heartbeat import HeartbeatLoop, HeartbeatResult

# --- Rule registry (flat namespace: aethon_rule_registry) ---
from aethon_rule_registry import RuleRegistry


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
    "execute_transition", "StateMachineEngine", "SchemaValidationError",
    "init_telemetry", "shutdown_telemetry",
    "redis_from_url",
    "ConnectionConfig", "create_connection", "create_channel",
    "ResilientConnection", "AsyncResilientConnection",
    "create_async_channel", "healthcheck", "async_healthcheck", "HealthResult",
    "reconnectable_exceptions",
    "CircuitBreaker",
    "HeartbeatLoop", "HeartbeatResult",
    "RuleRegistry",
    "AsyncMessageHandler",
    "DLQRequired",
    "HandlerContext",
    "MessageHandler",
    "StreamHandler",
    "idempotent_consumer",
    "publish_with_trace_id",
    "validate_message",
]
