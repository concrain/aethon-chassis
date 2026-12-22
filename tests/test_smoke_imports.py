"""Every re-exported symbol must resolve to the correct object from the correct package."""

import importlib

import pytest

# (chassis_symbol, source_module, source_symbol)
EXPECTED_EXPORTS = [
    # State mutation (aethon_state_machine)
    ("execute_transition", "aethon_state_machine", "execute_transition"),
    ("StateMachineEngine", "aethon_state_machine", "StateMachineEngine"),
    ("SchemaValidationError", "aethon_state_machine", "SchemaValidationError"),
    # Observability (aethon.otel)
    ("init_telemetry", "aethon.otel", "init_telemetry"),
    ("openobserve_headers", "aethon.otel", "openobserve_headers"),
    ("shutdown_telemetry", "aethon.otel", "shutdown_telemetry"),
    ("trace_all", "aethon.otel", "trace_all"),
    ("TRACED", "aethon_chassis.traced", "TRACED"),
    # Infrastructure (aethon.redis)
    ("redis_from_url", "aethon.redis", "redis_from_url"),
    ("redis_from_url_async", "aethon.redis", "redis_from_url_async"),
    ("emit_event", "aethon.redis.ops", "emit"),
    # Health (chassis-owned canonical types, ADR-096)
    ("HealthResult", "aethon_chassis.health", "HealthResult"),
    ("HealthServer", "aethon_chassis.health_server", "HealthServer"),
    ("HealthStatus", "aethon_chassis.health", "HealthStatus"),
    ("PostgresHealthResult", "aethon_chassis.health", "PostgresHealthResult"),
    ("from_rabbitmq", "aethon_chassis.health", "from_rabbitmq"),
    ("from_postgres", "aethon_chassis.health", "from_postgres"),
    ("sync_check", "aethon_chassis.health", "sync_check"),
    # Transport (aethon.rabbitmq)
    ("ConnectionConfig", "aethon.rabbitmq", "ConnectionConfig"),
    ("create_connection", "aethon.rabbitmq", "create_connection"),
    ("create_channel", "aethon.rabbitmq", "create_channel"),
    ("ResilientConnection", "aethon.rabbitmq", "ResilientConnection"),
    ("AsyncResilientConnection", "aethon.rabbitmq", "AsyncResilientConnection"),
    ("create_async_channel", "aethon.rabbitmq", "create_async_channel"),
    ("healthcheck", "aethon.rabbitmq", "healthcheck"),
    ("async_healthcheck", "aethon.rabbitmq", "async_healthcheck"),
    ("reconnectable_exceptions", "aethon.rabbitmq", "reconnectable_exceptions"),
    # Transport — Redis Streams (aethon.stream_consumer)
    ("StreamConsumer", "aethon.stream_consumer", "StreamConsumer"),
    ("ConsumerConfig", "aethon.stream_consumer", "ConsumerConfig"),
    ("StreamEntry", "aethon.stream_consumer", "StreamEntry"),
    ("EntryHandler", "aethon.stream_consumer", "EntryHandler"),
    ("bootstrap_groups", "aethon.stream_consumer", "bootstrap_groups"),
    ("pel_reclaim", "aethon.stream_consumer", "pel_reclaim"),
    ("decode_entry", "aethon.stream_consumer", "decode_entry"),
    # Resilience (aethon.circuit_breaker)
    ("CircuitBreaker", "aethon.circuit_breaker", "CircuitBreaker"),
    ("CircuitOpenError", "aethon.circuit_breaker", "CircuitOpenError"),
    # Heartbeat (aethon.heartbeat)
    ("HeartbeatLoop", "aethon.heartbeat", "HeartbeatLoop"),
    ("HeartbeatResult", "aethon.heartbeat", "HeartbeatResult"),
    # Rules (aethon_rule_registry)
    ("RuleRegistry", "aethon_rule_registry", "RuleRegistry"),
    # Idempotent consumer (aethon_idempotent_consumer)
    ("idempotent_consumer", "aethon_idempotent_consumer", "idempotent_consumer"),
    ("HandlerContext", "aethon_idempotent_consumer", "HandlerContext"),
    ("MessageHandler", "aethon_idempotent_consumer", "MessageHandler"),
    ("StreamHandler", "aethon_idempotent_consumer", "StreamHandler"),
    ("AsyncMessageHandler", "aethon_idempotent_consumer", "AsyncMessageHandler"),
    ("AsyncStreamHandler", "aethon_idempotent_consumer", "AsyncStreamHandler"),
    ("DLQRequired", "aethon_idempotent_consumer", "DLQRequired"),
    (
        "async_check_retry_budget",
        "aethon_idempotent_consumer",
        "async_check_retry_budget",
    ),
    (
        "async_cleanup_and_increment",
        "aethon_idempotent_consumer",
        "async_cleanup_and_increment",
    ),
    (
        "async_idempotent_consumer",
        "aethon_idempotent_consumer",
        "async_idempotent_consumer",
    ),
    # Idempotent producer (aethon_idempotent_producer)
    ("publish_with_trace_id", "aethon_idempotent_producer", "publish_with_trace_id"),
    ("validate_message", "aethon_idempotent_producer", "validate_message"),
    # Template Method pattern (aethon_template_pattern)
    ("TemplateMethod", "aethon_template_pattern", "TemplateMethod"),
    ("AsyncTemplateMethod", "aethon_template_pattern", "AsyncTemplateMethod"),
    # Schema validation (aethon_schema_validator)
    ("validate", "aethon_schema_validator", "validate"),
    ("validate_by_name", "aethon_schema_validator", "validate_by_name"),
    ("load_schema", "aethon_schema_validator", "load_schema"),
    ("load_schema_by_name", "aethon_schema_validator", "load_schema_by_name"),
    ("ValidationResult", "aethon_schema_validator", "ValidationResult"),
    # Postgres (aethon_schema_driven_postgres)
    ("PoolManager", "aethon_schema_driven_postgres", "PoolManager"),
    ("PoolConfig", "aethon_schema_driven_postgres", "PoolConfig"),
    ("PoolStatus", "aethon_schema_driven_postgres", "PoolStatus"),
    ("SchemaDrivenTable", "aethon_schema_driven_postgres", "SchemaDrivenTable"),
    ("close_pool", "aethon_schema_driven_postgres", "close_pool"),
    ("create_pool", "aethon_schema_driven_postgres", "create_pool"),
    ("discover_migrations", "aethon_schema_driven_postgres", "discover_migrations"),
    ("migrate", "aethon_schema_driven_postgres", "migrate"),
    ("shutdown", "aethon_schema_driven_postgres", "shutdown"),
    ("startup", "aethon_schema_driven_postgres", "startup"),
    ("pg_healthcheck", "aethon_schema_driven_postgres", "healthcheck"),
    # Deadlock prevention (aethon_deadlock)
    ("AsyncDeadlockDetector", "aethon_deadlock", "AsyncDeadlockDetector"),
    ("AsyncLeaseManager", "aethon_deadlock", "AsyncLeaseManager"),
    ("AsyncResourceGraph", "aethon_deadlock", "AsyncResourceGraph"),
    ("DeadlockDetected", "aethon_deadlock", "DeadlockDetected"),
    ("DeadlockDetector", "aethon_deadlock", "DeadlockDetector"),
    ("LeaseManager", "aethon_deadlock", "LeaseManager"),
    ("ResourceGraph", "aethon_deadlock", "ResourceGraph"),
    ("ResourceOrder", "aethon_deadlock", "ResourceOrder"),
    ("ScopedGate", "aethon_deadlock", "ScopedGate"),
    ("Strategy", "aethon_deadlock", "Strategy"),
    # Command execution enforcement (aethon_chassis.command)
    ("CommandError", "aethon_chassis.command", "CommandError"),
    ("Waterfall", "aethon_chassis.waterfall", "Waterfall"),
    ("run_or_fail", "aethon_chassis.command", "run_or_fail"),
    ("run_or_fail_async", "aethon_chassis.command", "run_or_fail_async"),
    # Exception handling helpers (aethon_chassis.suppress)
    ("log_and_reraise", "aethon_chassis.suppress", "log_and_reraise"),
    ("log_and_suppress", "aethon_chassis.suppress", "log_and_suppress"),
    # Resilience — exceptions (aethon_resilience)
    ("ResilienceError", "aethon_resilience", "ResilienceError"),
    ("AllAttemptsFailedError", "aethon_resilience", "AllAttemptsFailedError"),
    ("BulkheadFullError", "aethon_resilience", "BulkheadFullError"),
    ("RateLimitExceededError", "aethon_resilience", "RateLimitExceededError"),
    ("TimeoutExceededError", "aethon_resilience", "TimeoutExceededError"),
    # Resilience — policies (aethon_resilience)
    ("BulkheadPolicy", "aethon_resilience", "BulkheadPolicy"),
    ("FallbackPolicy", "aethon_resilience", "FallbackPolicy"),
    ("RateLimiterPolicy", "aethon_resilience", "RateLimiterPolicy"),
    ("RetryPolicy", "aethon_resilience", "RetryPolicy"),
    ("TimeoutPolicy", "aethon_resilience", "TimeoutPolicy"),
    # Resilience — results (aethon_resilience)
    ("RateLimitResult", "aethon_resilience", "RateLimitResult"),
    ("ResilientResult", "aethon_resilience", "ResilientResult"),
    ("RetryResult", "aethon_resilience", "RetryResult"),
    # Resilience — protocol (aethon_resilience)
    ("CircuitBreakerProtocol", "aethon_resilience", "CircuitBreakerProtocol"),
    # Resilience — sync primitives (aethon_resilience)
    ("Bulkhead", "aethon_resilience", "Bulkhead"),
    ("RateLimiter", "aethon_resilience", "RateLimiter"),
    ("resilient", "aethon_resilience", "resilient"),
    ("retry_sync", "aethon_resilience", "retry_sync"),
    ("timeout_sync", "aethon_resilience", "timeout_sync"),
    ("with_fallback", "aethon_resilience", "with_fallback"),
    # Resilience — async primitives (aethon_resilience)
    ("AsyncBulkhead", "aethon_resilience", "AsyncBulkhead"),
    ("AsyncRateLimiter", "aethon_resilience", "AsyncRateLimiter"),
    ("resilient_async", "aethon_resilience", "resilient_async"),
    ("retry_async", "aethon_resilience", "retry_async"),
    ("timeout_async", "aethon_resilience", "timeout_async"),
    ("with_fallback_async", "aethon_resilience", "with_fallback_async"),
]


def test_full_import():
    """Full module import exercises all __init__.py lines sequentially — catches
    import-order conflicts, circular transitive imports, module-level side effects."""
    import aethon_chassis

    assert len(aethon_chassis.__all__) == 111


def test_all_matches_expected():
    """__all__ and EXPECTED_EXPORTS must agree — single source of truth."""
    import aethon_chassis

    assert set(aethon_chassis.__all__) == {s for s, _, _ in EXPECTED_EXPORTS}


@pytest.mark.parametrize("chassis_symbol,source_module,source_symbol", EXPECTED_EXPORTS)
def test_import_exists(chassis_symbol, source_module, source_symbol):
    """Every re-exported symbol resolves."""
    import aethon_chassis

    assert hasattr(
        aethon_chassis, chassis_symbol
    ), f"aethon_chassis.{chassis_symbol} not found"


@pytest.mark.parametrize("chassis_symbol,source_module,source_symbol", EXPECTED_EXPORTS)
def test_import_identity(chassis_symbol, source_module, source_symbol):
    """Chassis re-export is the same object as the source package export.
    This is the core contract: one import path, same object."""
    import aethon_chassis

    source_mod = importlib.import_module(source_module)
    chassis_obj = getattr(aethon_chassis, chassis_symbol)
    source_obj = getattr(source_mod, source_symbol)
    assert (
        chassis_obj is source_obj
    ), f"aethon_chassis.{chassis_symbol} is not {source_module}.{source_symbol}"
