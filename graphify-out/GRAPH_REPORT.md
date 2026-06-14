# Graph Report - chassis  (2026-06-14)

## Corpus Check
- 8 files · ~1,135 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 68 nodes · 62 edges · 17 communities (7 shown, 10 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1e1a44dc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]
- [[_COMMUNITY_Community 10|Community 10]]
- [[_COMMUNITY_Community 11|Community 11]]
- [[_COMMUNITY_Community 12|Community 12]]
- [[_COMMUNITY_Community 13|Community 13]]
- [[_COMMUNITY_Community 14|Community 14]]
- [[_COMMUNITY_Community 15|Community 15]]
- [[_COMMUNITY_Community 16|Community 16]]

## God Nodes (most connected - your core abstractions)
1. `aethon-chassis README` - 14 edges
2. `aethon-chassis` - 6 edges
3. `aethon-agent-protocol (Tier 2)` - 4 edges
4. `_chassis_requires()` - 3 edges
5. `test_full_import()` - 3 edges
6. `test_all_matches_expected()` - 3 edges
7. `test_import_exists()` - 3 edges
8. `test_import_identity()` - 3 edges
9. `Usage` - 3 edges
10. `aethon-otel-python (Tier 3)` - 3 edges

## Surprising Connections (you probably didn't know these)
- `aethon-chassis Changelog` --references--> `aethon-chassis README`  [EXTRACTED]
  CHANGELOG.md → README.md
- `aethon-chassis Changelog` --cites--> `ADR-058 Chassis Pattern`  [EXTRACTED]
  CHANGELOG.md → README.md

## Communities (17 total, 10 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.14
Nodes (13): Every re-exported symbol must resolve to the correct object from the correct pac, Full module import exercises all __init__.py lines sequentially — catches     im, Full module import exercises all __init__.py lines sequentially — catches     im, __all__ and EXPECTED_EXPORTS must agree — single source of truth., __all__ and EXPECTED_EXPORTS must agree — single source of truth., Every re-exported symbol resolves., Every re-exported symbol resolves., Chassis re-export is the same object as the source package export.     This is t (+5 more)

### Community 1 - "Community 1"
Cohesion: 0.2
Nodes (8): aethon-chassis, code:toml (# pixi.toml), code:python (from aethon_state_machine import EventStore, StoryHash  # ad), Dependency graph, Install, Usage, Version governance, What's included (v0.1.0)

### Community 2 - "Community 2"
Cohesion: 0.38
Nodes (7): aethon-chassis Changelog, ADR-054 Canonical Version Pins, ADR-058 Chassis Pattern, aethon-chassis README, aethon-event-state (Tier 2), brain/config/canonical.yaml, Service Chassis Pattern

### Community 3 - "Community 3"
Cohesion: 0.5
Nodes (4): _chassis_requires(), brain/config/canonical.yaml versions match what's actually installed., Return set of package names the chassis actually depends on., test_canonical_matches_installed()

### Community 4 - "Community 4"
Cohesion: 0.5
Nodes (3): [0.1.0] — 2026-05-29, Added, Changelog

### Community 5 - "Community 5"
Cohesion: 0.5
Nodes (4): aethon-agent-protocol (Tier 2), InvokerBase, WorkerBase, WorkerVerdict

### Community 7 - "Community 7"
Cohesion: 0.67
Nodes (3): aethon-otel-python (Tier 3), configure_logging, init_tracer

## Knowledge Gaps
- **34 isolated node(s):** `Chassis has zero logic — only imports, __version__, __all__, and docstrings.`, `brain/config/canonical.yaml versions match what's actually installed.`, `Return set of package names the chassis actually depends on.`, `Every re-exported symbol must resolve to the correct object from the correct pac`, `Full module import exercises all __init__.py lines sequentially — catches     im` (+29 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `aethon-chassis README` connect `Community 2` to `Community 5`, `Community 7`, `Community 11`, `Community 12`, `Community 13`, `Community 14`, `Community 15`, `Community 16`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Why does `aethon-agent-protocol (Tier 2)` connect `Community 5` to `Community 2`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Why does `aethon-otel-python (Tier 3)` connect `Community 7` to `Community 2`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **What connects `Chassis has zero logic — only imports, __version__, __all__, and docstrings.`, `brain/config/canonical.yaml versions match what's actually installed.`, `Return set of package names the chassis actually depends on.` to the rest of the system?**
  _34 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.14 - nodes in this community are weakly interconnected._