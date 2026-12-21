"""Tests for aethon_chassis.health — unified health types and adapters (ADR-096 Phase 2)."""

import asyncio

import pytest

from aethon_chassis.health import (
    HealthResult,
    HealthStatus,
    PostgresHealthResult,
    from_postgres,
    from_rabbitmq,
    sync_check,
)


class TestHealthStatus:
    def test_values(self):
        assert HealthStatus.HEALTHY.value == "healthy"
        assert HealthStatus.DEGRADED.value == "degraded"
        assert HealthStatus.UNHEALTHY.value == "unhealthy"


class TestHealthResult:
    def test_healthy_when_healthy(self):
        r = HealthResult(status=HealthStatus.HEALTHY, latency_ms=1.0)
        assert r.healthy is True

    def test_healthy_when_degraded(self):
        r = HealthResult(status=HealthStatus.DEGRADED, latency_ms=500.0)
        assert r.healthy is True

    def test_not_healthy_when_unhealthy(self):
        r = HealthResult(status=HealthStatus.UNHEALTHY, latency_ms=0.0, error="down")
        assert r.healthy is False

    def test_error_defaults_to_none(self):
        r = HealthResult(status=HealthStatus.HEALTHY, latency_ms=1.0)
        assert r.error is None

    def test_frozen(self):
        r = HealthResult(status=HealthStatus.HEALTHY, latency_ms=1.0)
        with pytest.raises(AttributeError):
            r.status = HealthStatus.UNHEALTHY  # type: ignore[misc]


class TestPostgresHealthResult:
    def test_liskov_substitution(self):
        pg = PostgresHealthResult(
            status=HealthStatus.DEGRADED,
            latency_ms=250.0,
            pool_size=10,
            pool_available=2,
        )
        assert isinstance(pg, HealthResult)
        assert pg.healthy is True
        assert pg.pool_size == 10
        assert pg.pool_available == 2

    def test_pool_defaults(self):
        pg = PostgresHealthResult(status=HealthStatus.HEALTHY, latency_ms=1.0)
        assert pg.pool_size == 0
        assert pg.pool_available == 0

    def test_passes_where_health_result_expected(self):
        def accept_health_result(r: HealthResult) -> HealthStatus:
            return r.status

        pg = PostgresHealthResult(
            status=HealthStatus.UNHEALTHY,
            latency_ms=0.0,
            error="pool exhausted",
            pool_size=10,
            pool_available=0,
        )
        assert accept_health_result(pg) == HealthStatus.UNHEALTHY


class TestFromRabbitmq:
    def test_healthy_result(self):
        from aethon.rabbitmq.health import HealthResult as RmqHealthResult

        rmq = RmqHealthResult(healthy=True, latency_ms=2.5, details="ok")
        result = from_rabbitmq(rmq)

        assert isinstance(result, HealthResult)
        assert result.status == HealthStatus.HEALTHY
        assert result.latency_ms == 2.5
        assert result.error is None

    def test_unhealthy_result(self):
        from aethon.rabbitmq.health import HealthResult as RmqHealthResult

        rmq = RmqHealthResult(
            healthy=False, latency_ms=0.0, details="connection refused"
        )
        result = from_rabbitmq(rmq)

        assert result.status == HealthStatus.UNHEALTHY
        assert result.latency_ms == 0.0
        assert result.error == "connection refused"

    def test_return_type_is_chassis_health_result(self):
        from aethon.rabbitmq.health import HealthResult as RmqHealthResult

        rmq = RmqHealthResult(healthy=True, latency_ms=1.0, details="ok")
        result = from_rabbitmq(rmq)
        assert type(result) is HealthResult


class TestFromPostgres:
    def test_healthy_result(self):
        from aethon_schema_driven_postgres.models import HealthResult as PgHealthResult
        from aethon_schema_driven_postgres.models import PoolStatus

        pg = PgHealthResult(
            status=PoolStatus.HEALTHY,
            latency_ms=3.0,
            pool_size=10,
            pool_available=8,
        )
        result = from_postgres(pg)

        assert isinstance(result, PostgresHealthResult)
        assert isinstance(result, HealthResult)
        assert result.status == HealthStatus.HEALTHY
        assert result.latency_ms == 3.0
        assert result.error is None
        assert result.pool_size == 10
        assert result.pool_available == 8

    def test_degraded_result(self):
        from aethon_schema_driven_postgres.models import HealthResult as PgHealthResult
        from aethon_schema_driven_postgres.models import PoolStatus

        pg = PgHealthResult(
            status=PoolStatus.DEGRADED,
            latency_ms=600.0,
            pool_size=10,
            pool_available=1,
        )
        result = from_postgres(pg)

        assert result.status == HealthStatus.DEGRADED
        assert result.healthy is True

    def test_unhealthy_result(self):
        from aethon_schema_driven_postgres.models import HealthResult as PgHealthResult
        from aethon_schema_driven_postgres.models import PoolStatus

        pg = PgHealthResult(
            status=PoolStatus.UNHEALTHY,
            latency_ms=0.0,
            pool_size=0,
            pool_available=0,
            error="connection refused",
        )
        result = from_postgres(pg)

        assert result.status == HealthStatus.UNHEALTHY
        assert result.healthy is False
        assert result.error == "connection refused"

    def test_return_type_is_postgres_health_result(self):
        from aethon_schema_driven_postgres.models import HealthResult as PgHealthResult
        from aethon_schema_driven_postgres.models import PoolStatus

        pg = PgHealthResult(
            status=PoolStatus.HEALTHY,
            latency_ms=1.0,
            pool_size=5,
            pool_available=5,
        )
        result = from_postgres(pg)
        assert type(result) is PostgresHealthResult


class TestSyncCheck:
    def test_wraps_sync_function(self):
        def check() -> HealthResult:
            return HealthResult(status=HealthStatus.HEALTHY, latency_ms=1.0)

        async_fn = sync_check(check)
        result = asyncio.run(async_fn())

        assert isinstance(result, HealthResult)
        assert result.status == HealthStatus.HEALTHY

    def test_preserves_function_name(self):
        def my_check() -> HealthResult:
            return HealthResult(status=HealthStatus.HEALTHY, latency_ms=0.0)

        wrapped = sync_check(my_check)
        assert wrapped.__name__ == "my_check"
