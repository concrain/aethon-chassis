"""Integration test: template-pattern through chassis import path.

Verifies that TemplateMethod and AsyncTemplateMethod work correctly
when imported via aethon_chassis rather than aethon_template_pattern directly.

DoD HANDOFF-17: "Integration test: base class runs full sequence
(setup -> execute -> teardown), subclass can't skip steps"
"""

from __future__ import annotations

import asyncio
from typing import Any

import pytest


class TestChassisTemplateMethodIntegration:
    """Full-sequence and skip-prevention tests through chassis import path."""

    def test_full_sequence_sync(self) -> None:
        """setup -> execute -> teardown called in order via chassis import."""
        from aethon_chassis import TemplateMethod

        class RecordingOp(TemplateMethod):
            def __init__(self) -> None:
                self.calls: list[str] = []

            def setup(self, ctx: dict[str, Any]) -> None:
                self.calls.append("setup")

            def execute(self, ctx: dict[str, Any]) -> Any:
                self.calls.append("execute")
                return "result"

            def teardown(
                self, ctx: dict[str, Any], error: BaseException | None
            ) -> None:
                self.calls.append("teardown")

        op = RecordingOp()
        result = op()
        assert result == "result"
        assert op.calls == ["setup", "execute", "teardown"]

    def test_subclass_cannot_skip_steps_sync(self) -> None:
        """Incomplete subclass raises TypeError at instantiation via chassis import."""
        from aethon_chassis import TemplateMethod

        class Incomplete(TemplateMethod):  # type: ignore[abstract]
            def setup(self, ctx: dict[str, Any]) -> None:
                pass

            def execute(self, ctx: dict[str, Any]) -> Any:
                return None

            # teardown deliberately missing

        with pytest.raises(TypeError):
            Incomplete()  # type: ignore[abstract]

    def test_full_sequence_async(self) -> None:
        """setup -> execute -> teardown called in order via chassis import (async)."""
        from aethon_chassis import AsyncTemplateMethod

        class AsyncRecordingOp(AsyncTemplateMethod):
            def __init__(self) -> None:
                self.calls: list[str] = []

            async def setup(self, ctx: dict[str, Any]) -> None:
                self.calls.append("setup")

            async def execute(self, ctx: dict[str, Any]) -> Any:
                self.calls.append("execute")
                return "async_result"

            async def teardown(
                self, ctx: dict[str, Any], error: BaseException | None
            ) -> None:
                self.calls.append("teardown")

        op = AsyncRecordingOp()
        result = asyncio.run(op())
        assert result == "async_result"
        assert op.calls == ["setup", "execute", "teardown"]

    def test_subclass_cannot_skip_steps_async(self) -> None:
        """Incomplete async subclass raises TypeError at instantiation via chassis import."""
        from aethon_chassis import AsyncTemplateMethod

        class IncompleteAsync(AsyncTemplateMethod):  # type: ignore[abstract]
            async def setup(self, ctx: dict[str, Any]) -> None:
                pass

            # execute and teardown deliberately missing

        with pytest.raises(TypeError):
            IncompleteAsync()  # type: ignore[abstract]

    def test_identity_with_source_package(self) -> None:
        """Chassis re-exports are the same objects as source package exports."""
        import aethon_template_pattern

        import aethon_chassis

        assert aethon_chassis.TemplateMethod is aethon_template_pattern.TemplateMethod
        assert (
            aethon_chassis.AsyncTemplateMethod
            is aethon_template_pattern.AsyncTemplateMethod
        )
