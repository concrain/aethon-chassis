"""Unified health types and adapters (ADR-096 Phase 2).

Chassis owns the canonical HealthStatus/HealthResult types. Source packages
(rabbitmq, postgres) keep their internal types unchanged. Adapters convert
at the boundary — explicit conversion, no type fragmentation, no circular deps.
"""

from __future__ import annotations

import asyncio
import functools
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from enum import Enum

from aethon.rabbitmq.health import HealthResult as RmqHealthResult
from aethon_schema_driven_postgres.models import HealthResult as PgHealthResult
from aethon_schema_driven_postgres.models import PoolStatus


class HealthStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


@dataclass(frozen=True)
class HealthResult:
    status: HealthStatus
    latency_ms: float
    error: str | None = None

    @property
    def healthy(self) -> bool:
        return self.status != HealthStatus.UNHEALTHY


@dataclass(frozen=True)
class PostgresHealthResult(HealthResult):
    pool_size: int = 0
    pool_available: int = 0


_POOL_STATUS_MAP: dict[PoolStatus, HealthStatus] = {
    PoolStatus.HEALTHY: HealthStatus.HEALTHY,
    PoolStatus.DEGRADED: HealthStatus.DEGRADED,
    PoolStatus.UNHEALTHY: HealthStatus.UNHEALTHY,
}


def from_rabbitmq(r: RmqHealthResult) -> HealthResult:
    return HealthResult(
        status=HealthStatus.HEALTHY if r.healthy else HealthStatus.UNHEALTHY,
        latency_ms=r.latency_ms,
        error=None if r.healthy else r.details,
    )


def from_postgres(r: PgHealthResult) -> PostgresHealthResult:
    return PostgresHealthResult(
        status=_POOL_STATUS_MAP[r.status],
        latency_ms=r.latency_ms,
        error=r.error,
        pool_size=r.pool_size,
        pool_available=r.pool_available,
    )


def sync_check(
    fn: Callable[[], HealthResult],
) -> Callable[[], Awaitable[HealthResult]]:
    @functools.wraps(fn)
    async def wrapper() -> HealthResult:
        return await asyncio.to_thread(fn)

    return wrapper
