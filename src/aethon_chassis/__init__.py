"""
aethon-chassis: One install, all cross-cutting concerns.

    from aethon_chassis import (
        # Health (chassis-owned canonical types, ADR-096)
        HealthResult, HealthStatus, PostgresHealthResult,
        from_rabbitmq, from_postgres, sync_check,
        # State mutation (schema-driven)
        execute_transition, StateMachineEngine, SchemaValidationError,
        # Observability
        init_telemetry, shutdown_telemetry, openobserve_headers,
        # Infrastructure
        redis_from_url, redis_from_url_async,
        # Transport — RabbitMQ
        ConnectionConfig, create_connection, create_channel,
        ResilientConnection, AsyncResilientConnection,
        create_async_channel, healthcheck, async_healthcheck,
        reconnectable_exceptions,
        # Transport — Redis Streams
        StreamConsumer, ConsumerConfig, StreamEntry, EntryHandler,
        bootstrap_groups, pel_reclaim, decode_entry,
        # Resilience
        CircuitBreaker,
        # Heartbeat
        HeartbeatLoop, HeartbeatResult,
        # Rules
        RuleRegistry,
        # Idempotent consumer
        idempotent_consumer, HandlerContext, MessageHandler, StreamHandler,
        AsyncMessageHandler, AsyncStreamHandler, DLQRequired,
        async_check_retry_budget, async_cleanup_and_increment,
        async_idempotent_consumer,
        # Idempotent producer
        publish_with_trace_id, validate_message,
        # Template Method pattern
        TemplateMethod, AsyncTemplateMethod,
        # Schema validation
        validate, load_schema, ValidationResult,
        # Deadlock prevention
        DeadlockDetector, AsyncDeadlockDetector, Strategy,
        LeaseManager, AsyncLeaseManager,
        ResourceGraph, AsyncResourceGraph,
        ResourceOrder, ScopedGate, DeadlockDetected,
        # Resilience primitives
        ResilienceError, AllAttemptsFailedError, BulkheadFullError,
        RateLimitExceededError, TimeoutExceededError,
        BulkheadPolicy, FallbackPolicy, RateLimiterPolicy,
        RetryPolicy, TimeoutPolicy,
        RateLimitResult, ResilientResult, RetryResult,
        CircuitBreakerProtocol,
        retry_sync, Bulkhead, RateLimiter, timeout_sync,
        with_fallback, resilient,
        retry_async, AsyncBulkhead, AsyncRateLimiter, timeout_async,
        with_fallback_async, resilient_async,
    )

    # Postgres (schema-driven)
        PoolManager, PoolConfig, SchemaDrivenTable,
        startup, shutdown, healthcheck as pg_healthcheck,
        create_pool, close_pool, migrate, discover_migrations,
    )

Removed from chassis (pipeline-specific, not sidecar):
    - aethon-gitlab — pipeline GitLab integration
"""
__version__ = "1.7.1"

# --- Resilience (namespace: aethon.circuit_breaker) ---
from aethon.circuit_breaker import CircuitBreaker, CircuitOpenError

# --- Heartbeat (namespace: aethon.heartbeat) ---
from aethon.heartbeat import HeartbeatLoop, HeartbeatResult

# --- Observability (namespace: aethon.otel) ---
from aethon.otel import init_telemetry, openobserve_headers, shutdown_telemetry, trace_all

# --- Transport (namespace: aethon.rabbitmq) ---
from aethon.rabbitmq import (
    AsyncResilientConnection,
    ConnectionConfig,
    ResilientConnection,
    async_healthcheck,
    create_async_channel,
    create_channel,
    create_connection,
    healthcheck,
    reconnectable_exceptions,
)

# --- Infrastructure (namespace: aethon.redis) ---
from aethon.redis import redis_from_url, redis_from_url_async
from aethon.redis.ops import (
    emit as emit_event,  # HSET + index + XADD atomically (the sidecar's Lua): the one way to record a fact and say it
)

# --- Transport — Redis Streams (namespace: aethon.stream_consumer) ---
from aethon.stream_consumer import (
    ConsumerConfig,
    EntryHandler,
    StreamConsumer,
    StreamEntry,
    bootstrap_groups,
    decode_entry,
    pel_reclaim,
)

# --- Deadlock prevention (flat namespace: aethon_deadlock) ---
from aethon_deadlock import (
    AsyncDeadlockDetector,
    AsyncLeaseManager,
    AsyncResourceGraph,
    DeadlockDetected,
    DeadlockDetector,
    LeaseManager,
    ResourceGraph,
    ResourceOrder,
    ScopedGate,
    Strategy,
)

# --- Idempotency (flat namespace: aethon_idempotent_*) ---
from aethon_idempotent_consumer import (
    AsyncMessageHandler,
    AsyncStreamHandler,
    DLQRequired,
    HandlerContext,
    MessageHandler,
    StreamHandler,
    async_check_retry_budget,
    async_cleanup_and_increment,
    async_idempotent_consumer,
    idempotent_consumer,
)
from aethon_idempotent_producer import publish_with_trace_id, validate_message

# --- Resilience (flat namespace: aethon_resilience) ---
from aethon_resilience import (
    # Exceptions
    AllAttemptsFailedError,
    # Async primitives
    AsyncBulkhead,
    AsyncRateLimiter,
    # Sync primitives
    Bulkhead,
    BulkheadFullError,
    # Policies
    BulkheadPolicy,
    # Protocol
    CircuitBreakerProtocol,
    FallbackPolicy,
    RateLimiter,
    RateLimiterPolicy,
    RateLimitExceededError,
    # Results
    RateLimitResult,
    ResilienceError,
    ResilientResult,
    RetryPolicy,
    RetryResult,
    TimeoutExceededError,
    TimeoutPolicy,
    resilient,
    resilient_async,
    retry_async,
    retry_sync,
    timeout_async,
    timeout_sync,
    with_fallback,
    with_fallback_async,
)

# --- Rule registry (flat namespace: aethon_rule_registry) ---
from aethon_rule_registry import RuleRegistry

# --- Postgres (flat namespace: aethon_schema_driven_postgres) ---
from aethon_schema_driven_postgres import (
    PoolConfig,
    PoolManager,
    PoolStatus,
    SchemaDrivenTable,
    close_pool,
    create_pool,
    discover_migrations,
    migrate,
    shutdown,
    startup,
)
from aethon_schema_driven_postgres import healthcheck as pg_healthcheck

# --- Schema validation (flat namespace: aethon_schema_validator) ---
from aethon_schema_validator import (
    ValidationResult,
    load_schema,
    load_schema_by_name,
    validate,
    validate_by_name,
)
from aethon_state_machine import SchemaValidationError, StateMachineEngine, execute_transition

# --- Template Method pattern (flat namespace: aethon_template_pattern) ---
from aethon_template_pattern import AsyncTemplateMethod, TemplateMethod

# --- Command execution enforcement (§50 error bubble-up) ---
from aethon_chassis.command import CommandError, run_or_fail, run_or_fail_async

# --- Health (chassis-owned canonical types, ADR-096 Phase 2) ---
from aethon_chassis.health import (
    HealthResult,
    HealthStatus,
    PostgresHealthResult,
    from_postgres,
    from_rabbitmq,
    sync_check,
)

# --- Health server (ADR-096 Phase 3) ---
from aethon_chassis.health_server import HealthServer
from aethon_chassis.suppress import log_and_reraise, log_and_suppress
from aethon_chassis.traced import TRACED
from aethon_chassis.waterfall import (
    Waterfall,  # the one logging pattern (Bazel --keep_going); brain/lib/waterfall.sh is its bash mirror
)

__all__ = [
    "HealthResult", "HealthStatus", "HealthServer", "PostgresHealthResult",
    "from_rabbitmq", "from_postgres", "sync_check",
    "execute_transition", "StateMachineEngine", "SchemaValidationError",
    "init_telemetry", "shutdown_telemetry", "openobserve_headers", "trace_all", "TRACED",
    "redis_from_url", "redis_from_url_async", "emit_event",
    "ConnectionConfig", "create_connection", "create_channel",
    "ResilientConnection", "AsyncResilientConnection",
    "create_async_channel", "healthcheck", "async_healthcheck",
    "reconnectable_exceptions",
    "StreamConsumer",
    "ConsumerConfig",
    "StreamEntry",
    "EntryHandler",
    "bootstrap_groups",
    "pel_reclaim",
    "decode_entry",
    "CircuitBreaker", "CircuitOpenError",
    "HeartbeatLoop", "HeartbeatResult",
    "RuleRegistry",
    "AsyncMessageHandler",
    "AsyncStreamHandler",
    "DLQRequired",
    "HandlerContext",
    "MessageHandler",
    "StreamHandler",
    "async_check_retry_budget",
    "async_cleanup_and_increment",
    "async_idempotent_consumer",
    "idempotent_consumer",
    "publish_with_trace_id",
    "validate_message",
    "AsyncTemplateMethod",
    "TemplateMethod",
    "validate", "validate_by_name",
    "load_schema", "load_schema_by_name",
    "ValidationResult",
    "PoolManager",
    "PoolConfig",
    "PoolStatus",
    "SchemaDrivenTable",
    "close_pool",
    "create_pool",
    "discover_migrations",
    "migrate",
    "shutdown",
    "startup",
    "pg_healthcheck",
    "AsyncDeadlockDetector",
    "AsyncLeaseManager",
    "AsyncResourceGraph",
    "DeadlockDetected",
    "DeadlockDetector",
    "LeaseManager",
    "ResourceGraph",
    "ResourceOrder",
    "ScopedGate",
    "Strategy",
    "CommandError",
    "run_or_fail", "Waterfall",
    "run_or_fail_async",
    "log_and_reraise",
    "log_and_suppress",
    # Resilience — exceptions
    "ResilienceError",
    "AllAttemptsFailedError",
    "BulkheadFullError",
    "RateLimitExceededError",
    "TimeoutExceededError",
    # Resilience — policies
    "BulkheadPolicy",
    "FallbackPolicy",
    "RateLimiterPolicy",
    "RetryPolicy",
    "TimeoutPolicy",
    # Resilience — results
    "RateLimitResult",
    "ResilientResult",
    "RetryResult",
    # Resilience — protocol
    "CircuitBreakerProtocol",
    # Resilience — sync primitives
    "Bulkhead",
    "RateLimiter",
    "resilient",
    "retry_sync",
    "timeout_sync",
    "with_fallback",
    # Resilience — async primitives
    "AsyncBulkhead",
    "AsyncRateLimiter",
    "resilient_async",
    "retry_async",
    "timeout_async",
    "with_fallback_async",
]
