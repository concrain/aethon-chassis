"""Exception handling helpers for ADR-102 error bubble-up enforcement."""

from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Generator


@contextmanager
def log_and_reraise(logger: logging.Logger, msg: str) -> Generator[None, None, None]:
    """Catch, log with full traceback, re-raise."""
    try:
        yield
    except Exception:
        logger.exception(msg)
        raise


@contextmanager
def log_and_suppress(
    logger: logging.Logger, msg: str, *, reason: str
) -> Generator[None, None, None]:
    """Explicit suppression with mandatory logging and reason."""
    try:
        yield
    except Exception:
        logger.warning("%s (suppressed: %s)", msg, reason)
