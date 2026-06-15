# Graph Report - chassis  (2026-06-15)

## Corpus Check
- 10 files · ~1,957 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 104 nodes · 99 edges · 12 communities (8 shown, 4 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `dd7893f9`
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

## God Nodes (most connected - your core abstractions)
1. `aethon-chassis README` - 14 edges
2. `TestChassisSchemaValidatorIntegration` - 8 edges
3. `TestChassisTemplateMethodIntegration` - 7 edges
4. `aethon-chassis` - 6 edges
5. `_chassis_requires()` - 4 edges
6. `aethon-agent-protocol (Tier 2)` - 4 edges
7. `test_canonical_matches_installed()` - 3 edges
8. `test_full_import()` - 3 edges
9. `test_all_matches_expected()` - 3 edges
10. `test_import_exists()` - 3 edges

## Surprising Connections (you probably didn't know these)
- `aethon-chassis Changelog` --references--> `aethon-chassis README`  [EXTRACTED]
  CHANGELOG.md → README.md
- `aethon-chassis Changelog` --cites--> `ADR-058 Chassis Pattern`  [EXTRACTED]
  CHANGELOG.md → README.md

## Communities (12 total, 4 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.09
Nodes (23): aethon-chassis Changelog, ADR-054 Canonical Version Pins, ADR-058 Chassis Pattern, aethon-agent-protocol (Tier 2), aethon-chassis README, aethon-circuit-breaker (Tier 2), aethon-event-state (Tier 2), aethon-gitlab (Tier 3) (+15 more)

### Community 1 - "Community 1"
Cohesion: 0.11
Nodes (11): Integration test: schema-validator through chassis import path.  Verifies that v, Create a minimal JSON Schema file for testing., Validate good/bad data through the chassis import path., validate, load_schema, ValidationResult importable from chassis., Good data returns valid=True through chassis path., Bad data returns valid=False with error messages through chassis path., Missing required field is caught through chassis path., Additional properties are rejected through chassis path. (+3 more)

### Community 2 - "Community 2"
Cohesion: 0.14
Nodes (8): Integration test: template-pattern through chassis import path.  Verifies that T, Full-sequence and skip-prevention tests through chassis import path., setup -> execute -> teardown called in order via chassis import., Incomplete subclass raises TypeError at instantiation via chassis import., setup -> execute -> teardown called in order via chassis import (async)., Incomplete async subclass raises TypeError at instantiation via chassis import., Chassis re-exports are the same objects as source package exports., TestChassisTemplateMethodIntegration

### Community 3 - "Community 3"
Cohesion: 0.14
Nodes (13): Every re-exported symbol must resolve to the correct object from the correct pac, Chassis re-export is the same object as the source package export.     This is t, Full module import exercises all __init__.py lines sequentially — catches     im, __all__ and EXPECTED_EXPORTS must agree — single source of truth., Every re-exported symbol resolves., Full module import exercises all __init__.py lines sequentially — catches     im, Chassis re-export is the same object as the source package export.     This is t, __all__ and EXPECTED_EXPORTS must agree — single source of truth. (+5 more)

### Community 4 - "Community 4"
Cohesion: 0.2
Nodes (8): aethon-chassis, code:toml (# pixi.toml), code:python (from aethon_state_machine import EventStore, StoryHash  # ad), Dependency graph, Install, Usage, Version governance, What's included (v0.1.0)

### Community 5 - "Community 5"
Cohesion: 0.53
Nodes (4): _chassis_requires(), brain/config/canonical.yaml versions match what's actually installed., Return set of package names the chassis actually depends on., test_canonical_matches_installed()

### Community 7 - "Community 7"
Cohesion: 0.5
Nodes (3): [0.1.0] — 2026-05-29, Added, Changelog

### Community 10 - "Community 10"
Cohesion: 0.67
Nodes (3): aethon-otel-python (Tier 3), configure_logging, init_tracer

## Knowledge Gaps
- **46 isolated node(s):** `Integration test: schema-validator through chassis import path.  Verifies that v`, `Create a minimal JSON Schema file for testing.`, `Validate good/bad data through the chassis import path.`, `validate, load_schema, ValidationResult importable from chassis.`, `Good data returns valid=True through chassis path.` (+41 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **4 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `aethon-chassis README` connect `Community 0` to `Community 10`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **What connects `Integration test: schema-validator through chassis import path.  Verifies that v`, `Create a minimal JSON Schema file for testing.`, `Validate good/bad data through the chassis import path.` to the rest of the system?**
  _46 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.09 - nodes in this community are weakly interconnected._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.11 - nodes in this community are weakly interconnected._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.14 - nodes in this community are weakly interconnected._
- **Should `Community 3` be split into smaller, more focused modules?**
  _Cohesion score 0.14 - nodes in this community are weakly interconnected._