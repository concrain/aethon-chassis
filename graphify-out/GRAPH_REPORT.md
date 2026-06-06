# Graph Report - /Users/concrain/aethon/infra/api/chassis  (2026-06-06)

## Corpus Check
- Corpus is ~1,110 words - fits in a single context window. You may not need a graph.

## Summary
- 50 nodes · 46 edges · 16 communities (5 shown, 11 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Smoke Import Tests|Smoke Import Tests]]
- [[_COMMUNITY_Version Consistency|Version Consistency]]
- [[_COMMUNITY_Chassis Core|Chassis Core]]
- [[_COMMUNITY_Agent Protocol|Agent Protocol]]
- [[_COMMUNITY_No-Code Guard|No-Code Guard]]
- [[_COMMUNITY_OTel Observability|OTel Observability]]
- [[_COMMUNITY_Lint Pass Fixture|Lint Pass Fixture]]
- [[_COMMUNITY_Lint Fail Fixture|Lint Fail Fixture]]
- [[_COMMUNITY_Chassis Init|Chassis Init]]
- [[_COMMUNITY_GitLab Client|GitLab Client]]
- [[_COMMUNITY_Rule Registry|Rule Registry]]
- [[_COMMUNITY_Heartbeat|Heartbeat]]
- [[_COMMUNITY_Changelog + ADR|Changelog + ADR]]
- [[_COMMUNITY_State Machine|State Machine]]
- [[_COMMUNITY_Circuit Breaker|Circuit Breaker]]
- [[_COMMUNITY_Redis Infrastructure|Redis Infrastructure]]

## God Nodes (most connected - your core abstractions)
1. `aethon-chassis README` - 14 edges
2. `aethon-agent-protocol (Tier 2)` - 4 edges
3. `_chassis_requires()` - 3 edges
4. `aethon-otel-python (Tier 3)` - 3 edges
5. `test_canonical_matches_installed()` - 2 edges
6. `test_full_import()` - 2 edges
7. `test_all_matches_expected()` - 2 edges
8. `test_import_exists()` - 2 edges
9. `test_import_identity()` - 2 edges
10. `aethon-chassis Changelog` - 2 edges

## Surprising Connections (you probably didn't know these)
- `aethon-chassis Changelog` --references--> `aethon-chassis README`  [EXTRACTED]
  CHANGELOG.md → README.md
- `aethon-chassis Changelog` --cites--> `ADR-058 Chassis Pattern`  [EXTRACTED]
  CHANGELOG.md → README.md

## Communities (16 total, 11 thin omitted)

### Community 0 - "Smoke Import Tests"
Cohesion: 0.2
Nodes (9): Every re-exported symbol must resolve to the correct object from the correct pac, Full module import exercises all __init__.py lines sequentially — catches     im, __all__ and EXPECTED_EXPORTS must agree — single source of truth., Every re-exported symbol resolves., Chassis re-export is the same object as the source package export.     This is t, test_all_matches_expected(), test_full_import(), test_import_exists() (+1 more)

### Community 1 - "Version Consistency"
Cohesion: 0.5
Nodes (4): _chassis_requires(), brain/config/canonical.yaml versions match what's actually installed., Return set of package names the chassis actually depends on., test_canonical_matches_installed()

### Community 2 - "Chassis Core"
Cohesion: 0.5
Nodes (5): ADR-054 Canonical Version Pins, aethon-chassis README, aethon-event-state (Tier 2), brain/config/canonical.yaml, Service Chassis Pattern

### Community 3 - "Agent Protocol"
Cohesion: 0.5
Nodes (4): aethon-agent-protocol (Tier 2), InvokerBase, WorkerBase, WorkerVerdict

### Community 5 - "OTel Observability"
Cohesion: 0.67
Nodes (3): aethon-otel-python (Tier 3), configure_logging, init_tracer

## Knowledge Gaps
- **24 isolated node(s):** `Chassis has zero logic — only imports, __version__, __all__, and docstrings.`, `brain/config/canonical.yaml versions match what's actually installed.`, `Return set of package names the chassis actually depends on.`, `Every re-exported symbol must resolve to the correct object from the correct pac`, `Full module import exercises all __init__.py lines sequentially — catches     im` (+19 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `aethon-chassis README` connect `Chassis Core` to `Agent Protocol`, `OTel Observability`, `GitLab Client`, `Rule Registry`, `Heartbeat`, `Changelog + ADR`, `State Machine`, `Circuit Breaker`, `Redis Infrastructure`?**
  _High betweenness centrality (0.241) - this node is a cross-community bridge._
- **Why does `aethon-agent-protocol (Tier 2)` connect `Agent Protocol` to `Chassis Core`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Why does `aethon-otel-python (Tier 3)` connect `OTel Observability` to `Chassis Core`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **What connects `Chassis has zero logic — only imports, __version__, __all__, and docstrings.`, `brain/config/canonical.yaml versions match what's actually installed.`, `Return set of package names the chassis actually depends on.` to the rest of the system?**
  _24 weakly-connected nodes found - possible documentation gaps or missing edges._