# Changelog

All notable changes to aethon-chassis will be documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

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
