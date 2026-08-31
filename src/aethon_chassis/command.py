"""Command execution with mandatory error bubble-up (§50 error bubble-up enforcement)."""

from __future__ import annotations

import asyncio
import subprocess
import sys


class CommandError(RuntimeError):
    """Raised when a subprocess exits non-zero."""

    def __init__(
        self,
        label: str,
        returncode: int,
        stdout: str,
        stderr: str,
    ) -> None:
        self.label = label
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr
        super().__init__(f"{label}: exit {returncode}")


def run_or_fail(label: str, cmd: list[str], **kwargs: object) -> str:
    """Run *cmd*, return stdout on success, raise on failure.

    Output is always captured (``capture_output=True, text=True``).
    On non-zero exit the captured output is printed and a
    :class:`CommandError` is raised with the full context.
    """
    kwargs.pop("check", None)
    result = subprocess.run(cmd, capture_output=True, text=True, **kwargs)
    if result.returncode != 0:
        print(result.stdout, end="")
        print(result.stderr, end="", file=sys.stderr)
        raise CommandError(label, result.returncode, result.stdout, result.stderr)
    return result.stdout


async def run_or_fail_async(label: str, cmd: list[str], **kwargs: object) -> str:
    """Async version of :func:`run_or_fail` using ``asyncio.create_subprocess_exec``."""
    kwargs.pop("check", None)
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        **kwargs,
    )
    stdout_bytes, stderr_bytes = await proc.communicate()
    stdout = stdout_bytes.decode() if stdout_bytes else ""
    stderr = stderr_bytes.decode() if stderr_bytes else ""
    if proc.returncode != 0:
        print(stdout, end="")
        print(stderr, end="", file=sys.stderr)
        raise CommandError(label, proc.returncode, stdout, stderr)
    return stdout
