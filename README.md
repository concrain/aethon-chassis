# aethon-chassis

One install for a Python service's cross-cutting concerns: a flat namespace that re-exports fifteen small, stateless sidecar libraries (Redis, RabbitMQ, Redis Streams, state machine, idempotent consumer/producer, circuit breaker, resilience, deadlock, heartbeat, rule registry, schema validation, OpenTelemetry, Postgres), plus a health server and a lint that keeps services honest about using them.

![Python 3.13](https://img.shields.io/badge/python-3.13-blue) ![pixi](https://img.shields.io/badge/built%20with-pixi-yellow) ![MIT](https://img.shields.io/badge/license-MIT-green)

## What this solves

Fifteen independent packages are the right unit for testing and versioning and the wrong unit for a service author, who would otherwise pick, pin and import each one and drift from every other service doing the same. The chassis is the single dependency: one `pixi.toml` line, one import path, one set of pinned versions. Each sidecar still stands alone and can be used without the chassis.

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/concrain/aethon-chassis/main/bootstrap.sh | bash
cd aethon/infra/sidecar/chassis && pixi install && pixi run test
```

The packages are path dependencies of each other, so they must sit side by side; `bootstrap.sh` clones all sixteen repos into that layout (see below). Then, in a service:

```toml
# pixi.toml
[pypi-dependencies]
aethon-chassis = { path = "../chassis", editable = true }
```

Tooling is [pixi](https://pixi.sh): a lockfile per package, pinned Python 3.13, and the same `pixi run test | lint | typecheck` in every repo.

## Quick start

```python
from aethon_chassis import (
    init_telemetry, redis_from_url, ConnectionConfig, AsyncResilientConnection,
    StateMachineEngine, execute_transition, AsyncStreamHandler,
    HealthServer, HealthResult, HealthStatus,
)

init_telemetry("orders")                                  # logs + traces + metrics
r = redis_from_url("redis://localhost:6379/0")
engine = StateMachineEngine.from_file("order.yaml")

class OrderEvents(AsyncStreamHandler):                     # dedup, guard, snapshot, retry budget
    expected_state = "pending"
    async def handle(self, ctx):
        execute_transition(r, store, ctx.story_id, ctx.message["event"], engine=engine,
                           hash_prefix="order:", stream_prefix="order:events:")

health = HealthServer(port=8080)                           # /healthz, /readyz
health.add_check("redis", lambda: ping(r))
await health.start()
```

Everything in that import is documented in its own repo; the chassis adds the health server, a `Waterfall` step runner for scripts, `run_or_fail` subprocess helpers and two logging context managers.

## Workspace layout

```text
aethon/
└── infra/
    ├── sidecar/
    │   ├── chassis/              ← this repo
    │   ├── circuit-breaker/      deadlock/            heartbeat/
    │   ├── idempotent-consumer/  idempotent-producer/
    │   ├── otel/                 rabbitmq/            redis/
    │   ├── resilience/           rule-registry/       schema-validator/
    │   ├── state-machine/        stream-consumer/     template-pattern/
    └── db/
        └── schema-driven/        ← aethon-schema-driven-postgres
```

## How the family fits together

```mermaid
flowchart TD
    subgraph msg["messaging"]
        direction TB
        rmq[rabbitmq] ~~~ sc[stream-consumer] ~~~ ic[idempotent-consumer] ~~~ ip[idempotent-producer]
    end
    subgraph st["state and data"]
        direction TB
        rd[redis] ~~~ sm[state-machine] ~~~ sv[schema-validator] ~~~ pg[schema-driven-postgres]
    end
    subgraph rel["reliability"]
        direction TB
        cb[circuit-breaker] ~~~ res[resilience] ~~~ dl[deadlock] ~~~ hb[heartbeat]
    end
    subgraph plat["platform"]
        direction TB
        ot[otel] ~~~ rr[rule-registry] ~~~ tp[template-pattern]
    end
    msg --> chassis
    st --> chassis
    rel --> chassis
    plat --> chassis
    chassis --> svc[your service]
```

Twelve of the fifteen have no dependency on each other. The exceptions: `redis` uses `schema-validator` and `state-machine` for its guarded emit; `rabbitmq` and `schema-driven-postgres` use `resilience` for backoff.

| Package | One line |
|---|---|
| [aethon-redis](https://github.com/concrain/aethon-redis) | client factory with safe timeouts, Sentinel URLs, atomic Lua ops |
| [aethon-rabbitmq](https://github.com/concrain/aethon-rabbitmq) | reconnecting pika / aio-pika connections, health |
| [aethon-stream-consumer](https://github.com/concrain/aethon-stream-consumer) | Redis Streams consumer groups, ACK, PEL reclaim |
| [aethon-state-machine](https://github.com/concrain/aethon-state-machine) | YAML-driven transitions, CAS executor, event stream |
| [aethon-idempotent-consumer](https://github.com/concrain/aethon-idempotent-consumer) | validate → dedup → guard → snapshot, retry budget, DLQ |
| [aethon-idempotent-producer](https://github.com/concrain/aethon-idempotent-producer) | trace_id on every published message |
| [aethon-circuit-breaker](https://github.com/concrain/aethon-circuit-breaker) | mutate, read back, verify; Redis-backed breaker |
| [aethon-resilience](https://github.com/concrain/aethon-resilience) | retry, bulkhead, rate limit, timeout, fallback, composed |
| [aethon-deadlock](https://github.com/concrain/aethon-deadlock) | leases, fencing tokens, wait-for graph, resource order |
| [aethon-heartbeat](https://github.com/concrain/aethon-heartbeat) | periodic reconciliation loop |
| [aethon-rule-registry](https://github.com/concrain/aethon-rule-registry) | regex → action table for failures |
| [aethon-schema-validator](https://github.com/concrain/aethon-schema-validator) | JSON Schema by name and version, results as data |
| [aethon-otel](https://github.com/concrain/aethon-otel) | one-call logs, traces, metrics; OpenObserve compose |
| [aethon-template-pattern](https://github.com/concrain/aethon-template-pattern) | setup / execute / teardown base class |
| [aethon-schema-driven-postgres](https://github.com/concrain/aethon-schema-driven-postgres) | pool with rotation, migrations, catalog-derived SQL |

## Health server

Two endpoints with different meanings, so a dependency outage never triggers a restart storm.

```mermaid
flowchart TD
    lb[load balancer / Docker] --> hz["/healthz · liveness · always 200"]
    lb --> rz["/readyz · readiness"]
    rz --> g["asyncio.gather(checks)"]
    g --> c1[redis] & c2[rabbitmq] & c3[postgres]
    c1 & c2 & c3 --> verdict{all HEALTHY or DEGRADED?}
    verdict -- yes --> ok[200]
    verdict -- no --> bad[503]
```

`HealthServer(port).add_check(name, coroutine)`; `from_rabbitmq` and `from_postgres` adapt the sidecars' own health results, `sync_check` wraps a blocking check.

## Chassis lint

`scripts/check-chassis-lint.sh src/` greps a service for raw primitives the chassis already wraps — a bare `HSET` on a state key, an ad-hoc `SETNX` dedup, a hand-rolled retry loop, `requests.post` without read-back — and fails the commit with the symbol to use instead. 22 rules; `# noqa` with a justification opts a line out.

## Development

```bash
pixi install
pixi run test        # pytest, coverage gate
pixi run lint        # ruff
pixi run typecheck   # pyright
```

## License

MIT. See [LICENSE](LICENSE).
