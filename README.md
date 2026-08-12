---
module: infra/sidecar/chassis
type: library
owner: god-node
depends: [infra/sidecar/circuit-breaker, infra/sidecar/deadlock, infra/sidecar/redis, infra/sidecar/heartbeat, infra/sidecar/idempotent-consumer, infra/sidecar/idempotent-producer, infra/sidecar/otel, infra/sidecar/schema-validator, infra/sidecar/stream-consumer, infra/sidecar/rabbitmq, infra/sidecar/template-pattern, infra/db/schema-driven, infra/sidecar/state-machine, infra/sidecar/rule-registry]
consumers: [infra/sidecar/integration-tests]
last-verified: 2026-08-12T08:48:21Z
---

# aethon-chassis

Service chassis — one install, all cross-cutting concerns.

## What breaks without this?

Without the chassis, every service must individually depend on, configure, and import 14 sidecar packages. Version drift between services becomes inevitable, import paths diverge, and onboarding a new service requires discovering the correct combination of packages. The chassis provides a single dependency with a flat namespace that re-exports every sidecar symbol.

## Install

```toml
# pixi.toml
[pypi-dependencies]
aethon-chassis = { path = "../chassis", editable = true }
```

## Usage

```python
from aethon_chassis import (
    # State mutation (schema-driven)
    execute_transition, StateMachineEngine, SchemaValidationError,
    # Observability
    init_telemetry, shutdown_telemetry,
    # Infrastructure — Redis
    redis_from_url, redis_from_url_async,
    # Transport — RabbitMQ
    ConnectionConfig, create_connection, create_channel,
    ResilientConnection, AsyncResilientConnection,
    create_async_channel, healthcheck, async_healthcheck, HealthResult,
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
    # Postgres (schema-driven)
    PoolManager, PoolConfig, PoolStatus, SchemaDrivenTable,
    startup, shutdown, create_pool, close_pool,
    migrate, discover_migrations, pg_healthcheck,
)
```

Advanced symbols not in the blessed set are available via direct package import:

```python
from aethon_state_machine import EventStore, StoryHash  # advanced — direct import
```

## How it works

```mermaid
graph TD
    SVC["Service code"]
    SVC -->|"from aethon_chassis import ..."| CHASSIS["aethon-chassis<br/>__init__.py re-exports"]

    subgraph tier1["Tier 1 — Infrastructure + Transport"]
        REDIS["aethon-redis<br/>redis_from_url, redis_from_url_async"]
        RABBIT["aethon-rabbitmq<br/>ConnectionConfig, ResilientConnection,<br/>create_connection, healthcheck"]
        STREAM["aethon-stream-consumer<br/>StreamConsumer, ConsumerConfig,<br/>bootstrap_groups, pel_reclaim"]
    end

    subgraph tier2["Tier 2 — Core Patterns"]
        SM["aethon-state-machine<br/>execute_transition, StateMachineEngine"]
        CB["aethon-circuit-breaker<br/>CircuitBreaker"]
        HB["aethon-heartbeat<br/>HeartbeatLoop, HeartbeatResult"]
        RR["aethon-rule-registry<br/>RuleRegistry"]
        TP["aethon-template-pattern<br/>TemplateMethod, AsyncTemplateMethod"]
        IC["aethon-idempotent-consumer<br/>idempotent_consumer, AsyncStreamHandler"]
        IP["aethon-idempotent-producer<br/>publish_with_trace_id, validate_message"]
        DL["aethon-deadlock<br/>DeadlockDetector, LeaseManager,<br/>ResourceGraph, ResourceOrder"]
    end

    subgraph tier3["Tier 3 — Integrations"]
        OTEL["aethon-otel-python<br/>init_telemetry, shutdown_telemetry"]
        SV["aethon-schema-validator<br/>validate, load_schema, ValidationResult"]
        PG["aethon-schema-driven-postgres<br/>PoolManager, SchemaDrivenTable, migrate"]
    end

    CHASSIS --> REDIS
    CHASSIS --> RABBIT
    CHASSIS --> STREAM
    CHASSIS --> SM
    CHASSIS --> CB
    CHASSIS --> HB
    CHASSIS --> RR
    CHASSIS --> TP
    CHASSIS --> IC
    CHASSIS --> IP
    CHASSIS --> DL
    CHASSIS --> OTEL
    CHASSIS --> SV
    CHASSIS --> PG
```

## What's included (v1.2.0)

| Package | Tier | Key symbols |
|---------|------|-------------|
| aethon-redis | 1 | `redis_from_url`, `redis_from_url_async` |
| aethon-rabbitmq | 1 | `ConnectionConfig`, `ResilientConnection`, `AsyncResilientConnection`, `create_connection`, `create_channel`, `create_async_channel`, `healthcheck`, `async_healthcheck`, `HealthResult`, `reconnectable_exceptions` |
| aethon-stream-consumer | 1 | `StreamConsumer`, `ConsumerConfig`, `StreamEntry`, `EntryHandler`, `bootstrap_groups`, `pel_reclaim`, `decode_entry` |
| aethon-state-machine | 2 | `execute_transition`, `StateMachineEngine`, `SchemaValidationError` |
| aethon-circuit-breaker | 2 | `CircuitBreaker` |
| aethon-heartbeat | 2 | `HeartbeatLoop`, `HeartbeatResult` |
| aethon-rule-registry | 2 | `RuleRegistry` |
| aethon-template-pattern | 2 | `TemplateMethod`, `AsyncTemplateMethod` |
| aethon-idempotent-consumer | 2b | `idempotent_consumer`, `HandlerContext`, `MessageHandler`, `StreamHandler`, `AsyncMessageHandler`, `AsyncStreamHandler`, `DLQRequired`, `async_idempotent_consumer`, `async_check_retry_budget`, `async_cleanup_and_increment` |
| aethon-idempotent-producer | 2b | `publish_with_trace_id`, `validate_message` |
| aethon-deadlock | 2c | `DeadlockDetector`, `AsyncDeadlockDetector`, `Strategy`, `LeaseManager`, `AsyncLeaseManager`, `ResourceGraph`, `AsyncResourceGraph`, `ResourceOrder`, `ScopedGate`, `DeadlockDetected` |
| aethon-otel-python | 3 | `init_telemetry`, `shutdown_telemetry` |
| aethon-schema-validator | 3 | `validate`, `load_schema`, `ValidationResult` |
| aethon-schema-driven-postgres | 3 | `PoolManager`, `PoolConfig`, `PoolStatus`, `SchemaDrivenTable`, `startup`, `shutdown`, `create_pool`, `close_pool`, `migrate`, `discover_migrations`, `pg_healthcheck` |

## Version governance

Version pins live in `brain/config/canonical.yaml` (ADR-054). The chassis consumes the SSOT — it does not duplicate it.

## Dependencies

All 14 PyPI deps in `pyproject.toml` / `pixi.toml` are pinned to `==<exact>` versions, cross-checked
against `brain/config/canonical.yaml` by `tests/test_version_consistency.py::test_canonical_matches_installed`.
Version bumps are explicit MRs — never silent upgrades. To re-pin after a `pixi update`: run
`brain/scripts/pin-pixi-deps.sh --apply`.

## References

- ADR: `brain/architecture/decisions/ADR-058-aethon-chassis-meta-package.md` (chassis pattern)
- ADR: `brain/architecture/decisions/ADR-054-config-control-plane.md` (version pin SSOT)
- `CHANGELOG.md` — per-symbol re-export history

## Dependency graph

See `graphify-out/GRAPH_REPORT.md` for the real dependency graph.


Last verified: 2026-08-08
