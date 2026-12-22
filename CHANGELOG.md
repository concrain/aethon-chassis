# Changelog

All notable changes to aethon-chassis will be documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.7.7] — 2026-12-22

system-refactor: openobserve_headers re-exported from the otel sidecar


## [1.7.6] — 2026-12-22

system-refactor: lock follows aethon-redis v1.7.0


## [1.7.5] — 2026-12-21

system-refactor: 7e.4 the lock follows aethon-redis's new dependency


## [1.7.4] — 2026-12-21

system-refactor: README links on the renamed keys


## [1.7.3] — 2026-12-21

system-refactor: the waterfall tells a refusal from the check crashing


## [1.7.2] — 2026-12-21

system-refactor: exec bit in git for 1 shebang scripts


## [1.7.1]

`Waterfall.step` checks every argv against `brain/lib/adoption.yaml` (`lib/adhoc_check.py`) before running it: an ad-hoc shape is refused (rc 3) and its log names the one way; `caller=` names the script whose homes apply. The bash and js bridges do the same.

## [1.7.0]

`Waterfall`: the one logging pattern (Bazel --keep_going) — every step runs to the end, each log kept under `.cache/drift/out/<thread>/`, one verdict at `end()`; `needs=` skips and still reports a dependent of a failed step. `brain/lib/waterfall.sh` (bash) and `brain/pipeline/workflows/lib/waterfall.js` (the workflows) are its bridges.

## [1.6.1]

`emit_event` exported: `aethon.redis.ops.emit` (HSET + index + XADD atomically) through the chassis, so no consumer imports the sidecar directly for it.

## [1.6.0] — 2026-12-16

phase 6: the hop classes traced at import


## [1.5.0] — 2026-09-13

[BIZ-000] chore: commit stragglers missed by epic commits


## [1.5.0] — 2026-09-11

### Added
- Re-export all 26 `aethon-resilience` symbols: 5 exceptions, 5 policies, 3 results, 1 protocol, 6 sync primitives, 6 async primitives
- `aethon-resilience` added to dependencies (Tier 2d)
- Chassis lint coverage for `aethon_resilience` module (`_IMPORT_BAN_ONLY`)

### Changed
- `__all__` expanded from 80 to 106 entries
- `__version__` bumped from 1.4.0 to 1.5.0
- Module docstring updated with resilience primitives section

## [1.4.0] — 2026-08-31

[BIZ-000] fix(chassis): align __version__ with pyproject.toml (1.4.0 was manually set, tag is 1.3.0)


## [1.4.0] — 2026-08-26

### Added
- `HealthServer` class in `aethon_chassis.health_server` — graduated L1/L2 health endpoints (ADR-096 Phase 3)
- `/healthz` (L1 liveness, self-only, always 200), `/readyz` (L2 readiness, runs registered checks, 200/503), `/health` (alias)
- `add_check(name, check_fn)` for registering async readiness checks; concurrent execution via `asyncio.gather`
- Re-exported `HealthServer` through `aethon_chassis` (`__all__` 74 → 75)
- `pytest-asyncio` dev dependency for health server tests
- Lint coverage self-check: `aethon_chassis.health` and `aethon_chassis.health_server` added to `_IMPORT_BAN_ONLY`

## [1.3.0] — 2026-08-17

### Added
- Expanded `check-chassis-lint.sh` from 3 to 19 rules across 9 categories (HANDOFF-50)
- Sidecar-internal exclusion -- linter skips `sidecar/*/src/` paths
- `# noqa` opt-out on all rules
- 4 new test fixtures: expanded violations, chassis usage, noqa, sidecar-internal
- `test-lint` pixi task chained into `test`

## [1.2.1] — 2026-08-12

[BIZ-000] feat(chassis): wire aethon-deadlock into chassis re-exports


## [1.2.0] — 2026-07-27

### Added
- Re-export `AsyncStreamHandler`, `async_check_retry_budget`, `async_cleanup_and_increment`, `async_idempotent_consumer` from `aethon-idempotent-consumer` v0.3.0 (EPIC-PSI-04)

## [1.1.0] — 2026-07-26

### Added
- Re-export `redis_from_url_async` from `aethon-redis` v1.2.0 (EPIC-PSI-03)

## [0.1.0] — 2026-05-29

### Added
- Initial release — meta-package with 19 re-exported symbols from 9 packages
- `pyproject.toml` with hatchling build backend and src/ layout
- `pixi.toml` with 9 editable dependencies for local development
- 3 test files: smoke imports, version consistency, no-code enforcement
- `check-chassis-lint.sh` service-level CI enforcement template
- ADR-058 documenting the chassis pattern
