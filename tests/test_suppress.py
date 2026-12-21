"""Tests for aethon_chassis.suppress — exception handling helpers (ADR-102)."""

import logging

import pytest

from aethon_chassis.suppress import log_and_reraise, log_and_suppress


class TestLogAndReraise:
    def test_reraises_exception(self):
        logger = logging.getLogger("test.reraise")
        with pytest.raises(ValueError, match="boom"):
            with log_and_reraise(logger, "operation failed"):
                raise ValueError("boom")

    def test_logs_exception(self, caplog):
        logger = logging.getLogger("test.reraise")
        with caplog.at_level(logging.ERROR, logger="test.reraise"):
            with pytest.raises(ValueError):
                with log_and_reraise(logger, "operation failed"):
                    raise ValueError("boom")
        assert "operation failed" in caplog.text

    def test_no_exception_passes_through(self):
        logger = logging.getLogger("test.reraise")
        with log_and_reraise(logger, "should not log"):
            pass


class TestLogAndSuppress:
    def test_suppresses_exception(self):
        logger = logging.getLogger("test.suppress")
        with log_and_suppress(logger, "cleanup failed", reason="non-critical teardown"):
            raise RuntimeError("ignored")

    def test_logs_at_warning(self, caplog):
        logger = logging.getLogger("test.suppress")
        with caplog.at_level(logging.WARNING, logger="test.suppress"):
            with log_and_suppress(
                logger, "cleanup failed", reason="non-critical teardown"
            ):
                raise RuntimeError("ignored")
        assert "cleanup failed" in caplog.text
        assert "non-critical teardown" in caplog.text

    def test_no_exception_passes_through(self):
        logger = logging.getLogger("test.suppress")
        with log_and_suppress(logger, "should not log", reason="n/a"):
            pass

    def test_reason_is_required(self):
        logger = logging.getLogger("test.suppress")
        with pytest.raises(TypeError):
            with log_and_suppress(logger, "msg"):  # type: ignore[call-arg]
                pass
