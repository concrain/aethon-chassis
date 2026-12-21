"""Tests for aethon_chassis.health_server — graduated L1/L2 health (ADR-096 Phase 3)."""

import asyncio
import json
import socket
import time

import pytest

from aethon_chassis.health import HealthResult, HealthStatus
from aethon_chassis.health_server import HealthServer


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


async def _request(port: int, path: str, method: str = "GET") -> tuple[int, dict | str]:
    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    writer.write(f"{method} {path} HTTP/1.1\r\nHost: localhost\r\n\r\n".encode())
    await writer.drain()
    data = await asyncio.wait_for(reader.read(4096), timeout=5.0)
    writer.close()
    await writer.wait_closed()
    text = data.decode("utf-8")
    status_line, _, body = text.partition("\r\n\r\n")
    status_code = int(status_line.split()[1])
    try:
        return status_code, json.loads(body)
    except json.JSONDecodeError:
        return status_code, body


@pytest.fixture
def server_port():
    return _free_port()


class TestHealthzEndpoint:
    @pytest.mark.asyncio
    async def test_always_200(self, server_port):
        srv = HealthServer(server_port)
        s = await srv.start()
        try:
            code, body = await _request(server_port, "/healthz")
            assert code == 200
            assert body == {"status": "healthy"}
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_200_even_with_unhealthy_checks(self, server_port):
        srv = HealthServer(server_port)

        async def bad_check() -> HealthResult:
            return HealthResult(
                status=HealthStatus.UNHEALTHY, latency_ms=0.0, error="down"
            )

        srv.add_check("broken", bad_check)
        s = await srv.start()
        try:
            code, _ = await _request(server_port, "/healthz")
            assert code == 200
        finally:
            s.close()
            await s.wait_closed()


class TestHealthAlias:
    @pytest.mark.asyncio
    async def test_alias_returns_same_as_healthz(self, server_port):
        srv = HealthServer(server_port)
        s = await srv.start()
        try:
            code_hz, body_hz = await _request(server_port, "/healthz")
            code_h, body_h = await _request(server_port, "/health")
            assert code_hz == code_h == 200
            assert body_hz == body_h
        finally:
            s.close()
            await s.wait_closed()


class TestReadyzEndpoint:
    @pytest.mark.asyncio
    async def test_no_checks_returns_200(self, server_port):
        srv = HealthServer(server_port)
        s = await srv.start()
        try:
            code, body = await _request(server_port, "/readyz")
            assert code == 200
            assert body["status"] == "healthy"
            assert body["components"] == {}
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_all_healthy_returns_200(self, server_port):
        srv = HealthServer(server_port)

        async def ok() -> HealthResult:
            return HealthResult(status=HealthStatus.HEALTHY, latency_ms=1.0)

        srv.add_check("redis", ok)
        srv.add_check("gitlab", ok)
        s = await srv.start()
        try:
            code, body = await _request(server_port, "/readyz")
            assert code == 200
            assert body["status"] == "healthy"
            assert "redis" in body["components"]
            assert "gitlab" in body["components"]
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_degraded_returns_200(self, server_port):
        srv = HealthServer(server_port)

        async def degraded() -> HealthResult:
            return HealthResult(status=HealthStatus.DEGRADED, latency_ms=500.0)

        srv.add_check("slow_dep", degraded)
        s = await srv.start()
        try:
            code, body = await _request(server_port, "/readyz")
            assert code == 200
            assert body["status"] == "degraded"
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_unhealthy_returns_503(self, server_port):
        srv = HealthServer(server_port)

        async def down() -> HealthResult:
            return HealthResult(
                status=HealthStatus.UNHEALTHY, latency_ms=0.0, error="gone"
            )

        srv.add_check("db", down)
        s = await srv.start()
        try:
            code, body = await _request(server_port, "/readyz")
            assert code == 503
            assert body["status"] == "unhealthy"
            assert body["components"]["db"]["error"] == "gone"
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_raising_check_becomes_unhealthy(self, server_port):
        srv = HealthServer(server_port)

        async def explode() -> HealthResult:
            raise RuntimeError("connection refused")

        srv.add_check("broken", explode)
        s = await srv.start()
        try:
            code, body = await _request(server_port, "/readyz")
            assert code == 503
            assert body["components"]["broken"]["status"] == "unhealthy"
            assert "connection refused" in body["components"]["broken"]["error"]
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_response_schema(self, server_port):
        srv = HealthServer(server_port)

        async def ok() -> HealthResult:
            return HealthResult(status=HealthStatus.HEALTHY, latency_ms=2.5)

        srv.add_check("redis", ok)
        s = await srv.start()
        try:
            _, body = await _request(server_port, "/readyz")
            assert "status" in body
            assert "latency_ms" in body
            assert "components" in body
            comp = body["components"]["redis"]
            assert "status" in comp
            assert "latency_ms" in comp
            assert "error" in comp
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_concurrent_execution(self, server_port):
        srv = HealthServer(server_port)

        async def slow_a() -> HealthResult:
            await asyncio.sleep(0.1)
            return HealthResult(status=HealthStatus.HEALTHY, latency_ms=100.0)

        async def slow_b() -> HealthResult:
            await asyncio.sleep(0.2)
            return HealthResult(status=HealthStatus.HEALTHY, latency_ms=200.0)

        srv.add_check("a", slow_a)
        srv.add_check("b", slow_b)
        s = await srv.start()
        try:
            t0 = time.monotonic()
            code, body = await _request(server_port, "/readyz")
            elapsed = time.monotonic() - t0
            assert code == 200
            assert elapsed < 0.4
            assert body["latency_ms"] == 200.0
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_worst_status_wins(self, server_port):
        srv = HealthServer(server_port)

        async def healthy() -> HealthResult:
            return HealthResult(status=HealthStatus.HEALTHY, latency_ms=1.0)

        async def degraded() -> HealthResult:
            return HealthResult(status=HealthStatus.DEGRADED, latency_ms=500.0)

        async def unhealthy() -> HealthResult:
            return HealthResult(
                status=HealthStatus.UNHEALTHY, latency_ms=0.0, error="down"
            )

        srv.add_check("ok", healthy)
        srv.add_check("slow", degraded)
        srv.add_check("dead", unhealthy)
        s = await srv.start()
        try:
            code, body = await _request(server_port, "/readyz")
            assert code == 503
            assert body["status"] == "unhealthy"
        finally:
            s.close()
            await s.wait_closed()


class TestAddCheck:
    def test_duplicate_name_raises(self):
        srv = HealthServer(9999)

        async def noop() -> HealthResult:
            return HealthResult(status=HealthStatus.HEALTHY, latency_ms=0.0)

        srv.add_check("redis", noop)
        with pytest.raises(ValueError, match="check 'redis' already registered"):
            srv.add_check("redis", noop)


class TestHttpEdgeCases:
    @pytest.mark.asyncio
    async def test_non_get_returns_404(self, server_port):
        srv = HealthServer(server_port)
        s = await srv.start()
        try:
            code, _ = await _request(server_port, "/healthz", method="POST")
            assert code == 404
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_unknown_path_returns_404(self, server_port):
        srv = HealthServer(server_port)
        s = await srv.start()
        try:
            code, _ = await _request(server_port, "/nonexistent")
            assert code == 404
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_malformed_request(self, server_port):
        srv = HealthServer(server_port)
        s = await srv.start()
        try:
            reader, writer = await asyncio.open_connection("127.0.0.1", server_port)
            writer.write(b"GARBAGE\r\n")
            await writer.drain()
            data = await asyncio.wait_for(reader.read(4096), timeout=5.0)
            writer.close()
            await writer.wait_closed()
            assert b"404" in data
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_connection_close_header(self, server_port):
        srv = HealthServer(server_port)
        s = await srv.start()
        try:
            reader, writer = await asyncio.open_connection("127.0.0.1", server_port)
            writer.write(b"GET /healthz HTTP/1.1\r\nHost: localhost\r\n\r\n")
            await writer.drain()
            data = await asyncio.wait_for(reader.read(4096), timeout=5.0)
            writer.close()
            await writer.wait_closed()
            assert b"Connection: close" in data
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_timeout_on_slow_client(self, server_port):
        import aethon_chassis.health_server as hs

        original = hs._READ_TIMEOUT
        hs._READ_TIMEOUT = 0.1
        srv = HealthServer(server_port)
        s = await srv.start()
        try:
            reader, writer = await asyncio.open_connection("127.0.0.1", server_port)
            await asyncio.sleep(0.3)
            writer.close()
            await writer.wait_closed()
        finally:
            hs._READ_TIMEOUT = original
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_handler_exception_logged(self, server_port):
        from unittest.mock import patch

        srv = HealthServer(server_port)
        s = await srv.start()
        try:
            with patch.object(srv, "_write", side_effect=RuntimeError("boom")):
                reader, writer = await asyncio.open_connection("127.0.0.1", server_port)
                writer.write(b"GET /healthz HTTP/1.1\r\nHost: localhost\r\n\r\n")
                await writer.drain()
                await asyncio.wait_for(reader.read(4096), timeout=2.0)
                writer.close()
                await writer.wait_closed()
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_writer_close_exception_suppressed(self, server_port):
        srv = HealthServer(server_port)
        original_handle = srv._handle

        async def patched_handle(reader, writer):
            original_close = writer.close

            def bad_close():
                original_close()
                raise OSError("already closed")

            writer.close = bad_close
            await original_handle(reader, writer)

        srv._handle = patched_handle
        s = await srv.start()
        try:
            reader, writer = await asyncio.open_connection("127.0.0.1", server_port)
            writer.write(b"GET /healthz HTTP/1.1\r\nHost: localhost\r\n\r\n")
            await writer.drain()
            await asyncio.wait_for(reader.read(4096), timeout=2.0)
            writer.close()
            await writer.wait_closed()
        finally:
            s.close()
            await s.wait_closed()


class TestServerLifecycle:
    @pytest.mark.asyncio
    async def test_start_returns_server(self, server_port):
        srv = HealthServer(server_port)
        s = await srv.start()
        try:
            assert isinstance(s, asyncio.Server)
            assert s.is_serving()
        finally:
            s.close()
            await s.wait_closed()

    @pytest.mark.asyncio
    async def test_close_stops_serving(self, server_port):
        srv = HealthServer(server_port)
        s = await srv.start()
        s.close()
        await s.wait_closed()
        assert not s.is_serving()
