"""Graduated health server — L1 liveness + L2 readiness (ADR-096 Phase 3).

Serves three endpoints on a dedicated port:
  /healthz  — L1 liveness (self-only, always 200)
  /readyz   — L2 readiness (runs registered checks, 200/503)
  /health   — backward-compat alias for /healthz
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
from collections.abc import Awaitable, Callable

from aethon_chassis.health import HealthResult, HealthStatus

logger = logging.getLogger(__name__)

_READ_TIMEOUT = 5.0


class HealthServer:
    def __init__(self, port: int) -> None:
        self._port = port
        self._checks: dict[str, Callable[[], Awaitable[HealthResult]]] = {}

    def add_check(
        self, name: str, check_fn: Callable[[], Awaitable[HealthResult]]
    ) -> None:
        if name in self._checks:
            raise ValueError(f"check '{name}' already registered")
        self._checks[name] = check_fn

    async def start(self) -> asyncio.Server:
        server = await asyncio.start_server(
            self._handle, "0.0.0.0", self._port
        )
        logger.info("Health server listening on port %d", self._port)
        return server

    async def _handle(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        try:
            request_line = await asyncio.wait_for(
                reader.readline(), timeout=_READ_TIMEOUT
            )
            request_str = request_line.decode("utf-8", errors="replace").strip()
            parts = request_str.split()
            if len(parts) < 2 or parts[0] != "GET":
                self._write(writer, 404, "text/plain", "Not Found")
                await writer.drain()
                return

            path = parts[1]

            if path in ("/healthz", "/health"):
                body = json.dumps({"status": "healthy"})
                self._write(writer, 200, "application/json", body)
            elif path == "/readyz":
                await self._handle_readyz(writer)
            else:
                self._write(writer, 404, "text/plain", "Not Found")

            await writer.drain()
        except asyncio.TimeoutError:
            pass
        except Exception:
            logger.exception("Health endpoint handler error")
        finally:
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:  # deliberate-suppress: socket teardown on dropped connection
                pass

    async def _handle_readyz(self, writer: asyncio.StreamWriter) -> None:
        if not self._checks:
            body = json.dumps(
                {"status": "healthy", "latency_ms": 0.0, "components": {}}
            )
            self._write(writer, 200, "application/json", body)
            return

        components: dict[str, dict[str, object]] = {}
        results = await asyncio.gather(
            *(self._run_check(name) for name in self._checks),
            return_exceptions=False,
        )

        worst = HealthStatus.HEALTHY
        max_latency = 0.0

        for name, result in zip(self._checks, results):
            components[name] = {
                "status": result.status.value,
                "latency_ms": result.latency_ms,
                "error": result.error,
            }
            if result.latency_ms > max_latency:
                max_latency = result.latency_ms
            if result.status == HealthStatus.UNHEALTHY:
                worst = HealthStatus.UNHEALTHY
            elif (
                result.status == HealthStatus.DEGRADED
                and worst != HealthStatus.UNHEALTHY
            ):
                worst = HealthStatus.DEGRADED

        status_code = 200 if worst != HealthStatus.UNHEALTHY else 503
        body = json.dumps(
            {
                "status": worst.value,
                "latency_ms": max_latency,
                "components": components,
            }
        )
        self._write(writer, status_code, "application/json", body)

    async def _run_check(self, name: str) -> HealthResult:
        check_fn = self._checks[name]
        t0 = time.monotonic()
        try:
            return await check_fn()
        except Exception as exc:
            elapsed = (time.monotonic() - t0) * 1000
            return HealthResult(
                status=HealthStatus.UNHEALTHY,
                latency_ms=elapsed,
                error=str(exc),
            )

    @staticmethod
    def _write(
        writer: asyncio.StreamWriter,
        status: int,
        content_type: str,
        body: str,
    ) -> None:
        reason = {200: "OK", 404: "Not Found", 503: "Service Unavailable"}.get(
            status, "Unknown"
        )
        encoded = body.encode("utf-8")
        header = (
            f"HTTP/1.1 {status} {reason}\r\n"
            f"Content-Type: {content_type}\r\n"
            f"Content-Length: {len(encoded)}\r\n"
            f"Connection: close\r\n"
            f"\r\n"
        )
        writer.write(header.encode("utf-8") + encoded)
