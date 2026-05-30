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
    # Event state
    parse_story_id, extract_story_id, story_id_from_labels,
    story_id_from_branch, parse_all_story_ids, get_service_repo,
    # Heartbeat
    HeartbeatLoop, HeartbeatResult,
    # Agent protocol
    InvokerBase, WorkerBase, WorkerVerdict, get_model,
    # GitLab
    GitLabClient,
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
| aethon-agent-protocol | 2 | `InvokerBase`, `WorkerBase`, `WorkerVerdict`, `get_model` |
| aethon-circuit-breaker | 2 | `CircuitBreaker` |
| aethon-event-state | 2 | `parse_story_id`, `extract_story_id`, `story_id_from_labels`, `story_id_from_branch`, `parse_all_story_ids`, `get_service_repo` |
| aethon-heartbeat | 2 | `HeartbeatLoop`, `HeartbeatResult` |
| aethon-rule-registry | 2 | `RuleRegistry` |
| aethon-gitlab | 3 | `GitLabClient` |
| aethon-otel-python | 3 | `init_tracer`, `configure_logging` |

## Version governance

Version pins live in `brain/config/canonical.yaml` (ADR-054). The chassis consumes the SSOT — it does not duplicate it.

## Dependency graph

See `graphify-out/GRAPH_REPORT.md` for the real dependency graph.
