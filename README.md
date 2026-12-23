---
module: infra/sidecar/chassis
type: library
owner: god-node
depends: [infra/sidecar/circuit-breaker, infra/sidecar/deadlock, infra/sidecar/redis, infra/sidecar/heartbeat, infra/sidecar/idempotent-consumer, infra/sidecar/idempotent-producer, infra/sidecar/otel, infra/sidecar/schema-validator, infra/sidecar/stream-consumer, infra/sidecar/rabbitmq, infra/sidecar/template-pattern, infra/db/schema-driven, infra/sidecar/state-machine, infra/sidecar/rule-registry]
consumers: [infra/sidecar/integration-tests]
related: [rules:rule:test-coverage-gates, rules:rule:pinned-runtimes]
last-verified: 2026-12-22T19:30:44Z
---

# aethon-chassis

Service chassis — one install, all cross-cutting concerns.

## What breaks without this?

Without the chassis, every service must individually depend on, configure, and import 14 sidecar packages. Version drift between services becomes inevitable, import paths diverge, and onboarding a new service requires discovering the correct combination of packages. The chassis provides a single dependency with a flat namespace that re-exports every sidecar symbol.

## Install

Every package in the family is a path dependency, so the repos must sit side by side in the layout below. One command lays it out:

```bash
curl -fsSL https://raw.githubusercontent.com/concrain/aethon-chassis/main/bootstrap.sh | bash
# or, with the chassis already cloned:
./bootstrap.sh ~/aethon
cd ~/aethon/infra/sidecar/chassis && pixi install && pixi run test
```

Then, in a service's `pixi.toml`:

```toml
[pypi-dependencies]
aethon-chassis = { path = "../chassis", editable = true }
```

Tooling is [pixi](https://pixi.sh): one lockfile per package, pinned Python, the same `pixi run test | lint | typecheck` tasks in every repo.

## Workspace layout

```text
aethon/
└── infra/
    ├── sidecar/
    │   ├── chassis/              ← this repo; re-exports everything below
    │   ├── circuit-breaker/      deadlock/           heartbeat/
    │   ├── idempotent-consumer/  idempotent-producer/
    │   ├── otel/                 rabbitmq/           redis/
    │   ├── resilience/           rule-registry/      schema-validator/
    │   ├── state-machine/        stream-consumer/    template-pattern/
    └── db/
        └── schema-driven/        ← aethon-schema-driven-postgres
```

```mermaid
flowchart TB
    subgraph tier1["Tier 1 — no aethon dependencies"]
        redis[aethon-redis]
        tp[aethon-template-pattern]
        sv[aethon-schema-validator]
        rr[aethon-rule-registry]
        res[aethon-resilience]
        otel[aethon-otel-python]
        rmq[aethon-rabbitmq]
        pg[aethon-schema-driven-postgres]
    end
    subgraph tier2["Tier 2 — built on Redis"]
        cb[aethon-circuit-breaker]
        hb[aethon-heartbeat]
        dl[aethon-deadlock]
        sm[aethon-state-machine]
        sc[aethon-stream-consumer]
        ic[aethon-idempotent-consumer]
        ip[aethon-idempotent-producer]
    end
    chassis[aethon-chassis]
    redis --> cb & hb & dl & sm & sc & ic & ip
    tier1 --> chassis
    tier2 --> chassis
    chassis --> svc[your service]
```

Each repo: `README.md` (what breaks without it, install, usage, how it works), `CHANGELOG.md`, `pixi.toml` + `pixi.lock`, `pyproject.toml`, `tests/` with a coverage gate, pyright, ruff. MIT licensed.

## Usage

```python
from aethon_chassis import (
    # State mutation (schema-driven)
    execute_transition, StateMachineEngine, SchemaValidationError,
    # Observability
    init_telemetry, shutdown_telemetry,
    # Infrastructure — Redis
    redis_from_url, redis_from_url_async, emit_event,
    # Health (chassis-owned, ADR-096)
    HealthResult, HealthStatus, HealthServer, PostgresHealthResult,
    from_rabbitmq, from_postgres, sync_check,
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
        REDIS["aethon-redis<br/>redis_from_url, redis_from_url_async, emit_event"]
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

## Health Server (ADR-096)

Graduated L1/L2 health endpoints. L1 (liveness) never checks external deps — prevents restart cascades. L2 (readiness) runs all registered checks.

```python
from aethon_chassis import HealthServer, HealthResult, HealthStatus
import os

server = HealthServer(port=int(os.environ["PROJECTOR_HEALTH_PORT"]))

async def check_redis() -> HealthResult:
    await redis.ping()
    return HealthResult(status=HealthStatus.HEALTHY, latency_ms=1.0)

server.add_check("redis", check_redis)
await server.start()
```

```mermaid
graph LR
    CLIENT["Docker / LB"]

    subgraph HS["HealthServer (port)"]
        HZ["/healthz — L1 liveness"]
        RZ["/readyz — L2 readiness"]
        HA["/health — alias"]
    end

    CLIENT -->|"healthcheck:"| HZ
    CLIENT -->|"dashboard"| RZ
    HA -->|"same handler"| HZ
    HZ -->|"always 200"| CLIENT

    RZ -->|"asyncio.gather"| C1["check: redis"]
    RZ -->|"asyncio.gather"| C2["check: gitlab"]
    RZ -->|"asyncio.gather"| C3["check: consumer_group"]

    C1 -->|"HealthResult"| RZ
    C2 -->|"HealthResult"| RZ
    C3 -->|"HealthResult"| RZ
    RZ -->|"200 / 503"| CLIENT
```

| Endpoint | Checks deps? | Response |
|----------|-------------|----------|
| `/healthz` | No — self-only | Always 200 |
| `/readyz` | Yes — all registered | 200 if all HEALTHY/DEGRADED, 503 if any UNHEALTHY |
| `/health` | No — alias | Same as `/healthz` |

## Chassis Linter

`check-chassis-lint.sh` enforces chassis usage patterns across services. It bans raw primitives that the chassis wraps, catching ad-hoc implementations before they create a second source of truth.

### Usage

```bash
# From a service directory
bash path/to/chassis/scripts/check-chassis-lint.sh src/

# In pre-commit hook
exec bash path/to/chassis/scripts/check-chassis-lint.sh src/
```

### Rules (22 total + coverage self-check)

| # | Label | Pattern | Use Instead |
|---|-------|---------|-------------|
| 1 | ban-raw-hset-state | `\.hset.*state:` | `execute_transition()` |
| 2 | ban-raw-redis-hset-status | `\.hset.*(state:story:\|initiative:\|epic:).*status` | `execute_transition()` |
| 3 | ban-raw-redis-eval-state | `\.eval.*HSET.*state` | `execute_transition()` |
| 4 | ban-adhoc-dedup | `SETNX.*dedup\|SETNX.*idempoten\|\.setnx.*seen` | `idempotent_consumer` / `publish_with_trace_id` |
| 5 | ban-adhoc-message-id-check | `message_id.*already\|if.*message_id.*in\|seen_ids.*add` | `idempotent_consumer` |
| 6 | ban-empty-trace-id | `trace_id = ""` | `publish_with_trace_id` |
| 7 | ban-raw-threading | `threading\.Thread\(` | chassis concurrency patterns |
| 8 | ban-adhoc-locking | `\.setnx.*lock\|\.set.*lock.*nx\|SETNX.*lock\|acquire.*lock.*redis` | `LeaseManager` / `AsyncLeaseManager` |
| 9 | ban-adhoc-resource-ordering | `lock.*order.*acqui\|sorted.*resource.*lock\|resource.*order.*lock` | `ResourceOrder` |
| 10 | ban-raw-redis-constructor | `redis\.Redis\(\|redis\.StrictRedis\(\|aioredis\.\|redis\.asyncio\.Redis\(` | `redis_from_url()` / `redis_from_url_async()` |
| 11 | ban-hardcoded-redis-url | `localhost:6379\|redis://127\.0\.0\.1\|redis://localhost` | canonical topology via env var or `canonical.yaml` |
| 12 | ban-adhoc-jsonschema | `jsonschema\.validate\(\|from jsonschema import` | `validate()` / `load_schema()` |
| 13 | ban-raw-pika | `import pika\|from pika import\|pika\.BlockingConnection\(\|pika\.ConnectionParameters` | `ConnectionConfig` / `create_connection` |
| 14 | ban-adhoc-channel-management | `\.channel\(` | `create_channel()` / `create_async_channel()` |
| 15 | ban-raw-xread | `\.xread\(\|\.xreadgroup\(\|XREAD\|XREADGROUP` | `StreamConsumer` / `ConsumerConfig` |
| 16 | ban-raw-xadd | `\.xadd\(` | `publish_with_trace_id` |
| 17 | ban-adhoc-circuit-breaker | `failure_count.*threshold\|consecutive.*fail.*open\|circuit.*state.*open\|half\.open` | `CircuitBreaker` |
| 18 | ban-adhoc-retry-backoff | `sleep.*retry\|backoff.*retry\|retry.*sleep\|exponential.*backoff` | `CircuitBreaker` with retry policy |
| 19 | ban-direct-sidecar-import | `from aethon_X import` / `from aethon.X import` (all 14 packages) | `from aethon_chassis import ...` |
| 20 | ban-raw-otel-provider | `TracerProvider(` / `MeterProvider(` | `init_telemetry()` |
| 21 | ban-raw-set-provider | `set_tracer_provider(` / `set_meter_provider(` | `init_telemetry()` |
| 22 | ban-raw-psycopg | `import psycopg` / `from psycopg import` / `psycopg.connect(` | `PoolManager` / `startup()` / `migrate()` |

A **coverage self-check** also runs: it parses `__init__.py` and FAILs if any re-exported module has no declared lint coverage. This auto-detects drift when new modules are added to chassis.

### Opt-out

Add `# noqa` to any line to suppress a rule for that line. Document the justification.

### Grep precision ceiling

This is pattern-based static analysis, not AST analysis. It catches the structural pattern (raw primitive where a chassis wrapper exists) but cannot distinguish object types. For example, rule 14 (`\.channel(`) matches any `.channel()` call, not just pika channels. `# noqa` is the escape valve for legitimate false positives.

### Pre-commit integration

Add to your service's `.pre-commit-config.yaml` or git hook:

```bash
bash path/to/chassis/scripts/check-chassis-lint.sh src/
```

### Maintenance

Adding a package to chassis `__init__.py` requires a corresponding `ban-direct-import` alternation branch in rule 19 and a `ban-raw-X` rule for the primitives it wraps. The coverage self-check will FAIL if a new module is re-exported without declaring lint coverage in `_USAGE_COVERED` or `_IMPORT_BAN_ONLY`.

## What's included (v1.7.5)

| Package | Tier | Key symbols |
|---------|------|-------------|
| chassis-health | 0 | `HealthResult`, `HealthStatus`, `HealthServer`, `PostgresHealthResult`, `from_rabbitmq`, `from_postgres`, `sync_check` |
| aethon-redis | 1 | `redis_from_url`, `redis_from_url_async`, `emit_event` |
| chassis (own) | 0 | `run_or_fail`, `run_or_fail_async`, `CommandError`, `log_and_reraise`, `log_and_suppress`, `Waterfall` (Bazel --keep_going: every step to the end, each log kept, one verdict; bridges `brain/lib/waterfall.sh` and `pipeline/workflows/lib/waterfall.js`) |
| aethon-rabbitmq | 1 | `ConnectionConfig`, `ResilientConnection`, `AsyncResilientConnection`, `create_connection`, `create_channel`, `create_async_channel`, `healthcheck`, `async_healthcheck`, `reconnectable_exceptions` |
| aethon-stream-consumer | 1 | `StreamConsumer`, `ConsumerConfig`, `StreamEntry`, `EntryHandler`, `bootstrap_groups`, `pel_reclaim`, `decode_entry` |
| aethon-state-machine | 2 | `execute_transition`, `StateMachineEngine`, `SchemaValidationError` |
| aethon-circuit-breaker | 2 | `CircuitBreaker` |
| aethon-heartbeat | 2 | `HeartbeatLoop`, `HeartbeatResult` |
| aethon-rule-registry | 2 | `RuleRegistry` |
| aethon-template-pattern | 2 | `TemplateMethod`, `AsyncTemplateMethod` |
| aethon-idempotent-consumer | 2b | `idempotent_consumer`, `HandlerContext`, `MessageHandler`, `StreamHandler`, `AsyncMessageHandler`, `AsyncStreamHandler`, `DLQRequired`, `async_idempotent_consumer`, `async_check_retry_budget`, `async_cleanup_and_increment` |
| aethon-idempotent-producer | 2b | `publish_with_trace_id`, `validate_message` |
| aethon-deadlock | 2c | `DeadlockDetector`, `AsyncDeadlockDetector`, `Strategy`, `LeaseManager`, `AsyncLeaseManager`, `ResourceGraph`, `AsyncResourceGraph`, `ResourceOrder`, `ScopedGate`, `DeadlockDetected` |
| aethon-resilience | 2d | `RetryPolicy`, `BulkheadPolicy`, `FallbackPolicy`, `RateLimiterPolicy`, `TimeoutPolicy`, `resilient`, `resilient_async`, `retry_sync`, `retry_async`, `Bulkhead`, `AsyncBulkhead`, `RateLimiter`, `AsyncRateLimiter`, `timeout_sync`, `timeout_async`, `with_fallback`, `with_fallback_async`, `CircuitBreakerProtocol`, `ResilientResult`, `RetryResult`, `RateLimitResult`, `ResilienceError`, `AllAttemptsFailedError`, `BulkheadFullError`, `RateLimitExceededError`, `TimeoutExceededError` |
| aethon-otel-python | 3 | `init_telemetry`, `shutdown_telemetry` |
| aethon-schema-validator | 3 | `validate`, `load_schema`, `ValidationResult` |
| aethon-schema-driven-postgres | 3 | `PoolManager`, `PoolConfig`, `PoolStatus`, `SchemaDrivenTable`, `startup`, `shutdown`, `create_pool`, `close_pool`, `migrate`, `discover_migrations`, `pg_healthcheck` |

## Version governance

Version pins live in `brain/config/canonical.yaml` (ADR-054). The chassis consumes the SSOT — it does not duplicate it.

## Dependencies

All 15 PyPI deps in `pyproject.toml` / `pixi.toml` are pinned to `==<exact>` versions, cross-checked
against `brain/config/canonical.yaml` by `tests/test_version_consistency.py::test_canonical_matches_installed`.
Version bumps are explicit MRs — never silent upgrades. To re-pin after a `pixi update`: run
`brain/scripts/pin-pixi-deps.sh --apply`.

## References

- ADR: `brain/architecture/decisions/ADR-058-aethon-chassis-meta-package.md` (chassis pattern)
- ADR: `brain/architecture/decisions/ADR-054-config-control-plane.md` (version pin SSOT)
- `CHANGELOG.md` — per-symbol re-export history

## Dependency graph

See `graphify-out/GRAPH_REPORT.md` for the real dependency graph.


Last verified: 2026-08-27T01:25:00Z

## License

MIT. See [LICENSE](LICENSE).
