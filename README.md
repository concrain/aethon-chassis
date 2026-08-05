---
module: infra/sidecar/chassis
type: library
owner: god-node
depends: [infra/sidecar/circuit-breaker, infra/sidecar/redis, infra/sidecar/heartbeat, infra/sidecar/idempotent-consumer, infra/sidecar/otel, infra/sidecar/schema-validator, infra/sidecar/stream-consumer]
consumers: [infra/gitlab-pipeline/projector]
---

# aethon-chassis

Service chassis — one install, all cross-cutting concerns.

## Install

```toml
# pixi.toml
[pypi-dependencies]
aethon-chassis = { path = "../chassis", editable = true }
```

## Usage

```python
from aethon_chassis import (
    # State mutation
    execute_transition,
    # Observability (v1)
    init_tracer, configure_logging,
    # Infrastructure
    redis_from_url,
    # Resilience
    CircuitBreaker,
    # Heartbeat
    HeartbeatLoop, HeartbeatResult,
    # Rules
    RuleRegistry,
)
```

Advanced symbols not in the blessed set are available via direct package import:

```python
from aethon_state_machine import EventStore, StoryHash  # advanced — direct import
```

## What's included (v0.1.0)

| Package | Tier | Symbols |
|---------|------|---------|
| aethon-redis | 1 | `redis_from_url` |
| aethon-state-machine | 2 | `execute_transition` |
| aethon-circuit-breaker | 2 | `CircuitBreaker` |
| aethon-heartbeat | 2 | `HeartbeatLoop`, `HeartbeatResult` |
| aethon-rule-registry | 2 | `RuleRegistry` |
| aethon-otel-python | 3 | `init_tracer`, `configure_logging` |

## Version governance

Version pins live in `brain/config/canonical.yaml` (ADR-054). The chassis consumes the SSOT — it does not duplicate it.

## Dependency graph

See `graphify-out/GRAPH_REPORT.md` for the real dependency graph.
