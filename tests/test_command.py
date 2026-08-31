"""Tests for aethon_chassis.command — error bubble-up enforcement (§50)."""

import subprocess

import pytest

from aethon_chassis.command import CommandError, run_or_fail, run_or_fail_async


class TestRunOrFailSuccess:
    def test_returns_stdout(self):
        assert run_or_fail("echo", ["echo", "hello"]) == "hello\n"

    def test_empty_stdout(self):
        assert run_or_fail("true", ["true"]) == ""


class TestRunOrFailFailure:
    def test_raises_command_error(self):
        with pytest.raises(CommandError) as exc_info:
            run_or_fail("failing-cmd", ["false"])
        assert exc_info.value.label == "failing-cmd"
        assert exc_info.value.returncode == 1

    def test_captures_stderr(self):
        with pytest.raises(CommandError) as exc_info:
            run_or_fail("bad", ["sh", "-c", "echo oops >&2; exit 1"])
        assert "oops" in exc_info.value.stderr

    def test_captures_stdout_on_failure(self):
        with pytest.raises(CommandError) as exc_info:
            run_or_fail("bad", ["sh", "-c", "echo partial; exit 1"])
        assert "partial" in exc_info.value.stdout


class TestCommandError:
    def test_inherits_runtime_error(self):
        assert issubclass(CommandError, RuntimeError)

    def test_message_format(self):
        err = CommandError("build", 2, "", "boom")
        assert str(err) == "build: exit 2"

    def test_attributes(self):
        err = CommandError("build", 2, "out", "err")
        assert err.label == "build"
        assert err.returncode == 2
        assert err.stdout == "out"
        assert err.stderr == "err"


class TestKwargsEnforcement:
    def test_stdout_devnull_raises_value_error(self):
        with pytest.raises(ValueError):
            run_or_fail("label", ["true"], stdout=subprocess.DEVNULL)

    def test_check_kwarg_stripped(self):
        with pytest.raises(CommandError):
            run_or_fail("label", ["false"], check=True)


class TestRunOrFailAsyncSuccess:
    @pytest.mark.asyncio
    async def test_returns_stdout(self):
        assert await run_or_fail_async("echo", ["echo", "hello"]) == "hello\n"

    @pytest.mark.asyncio
    async def test_empty_stdout(self):
        assert await run_or_fail_async("true", ["true"]) == ""


class TestRunOrFailAsyncFailure:
    @pytest.mark.asyncio
    async def test_raises_command_error(self):
        with pytest.raises(CommandError) as exc_info:
            await run_or_fail_async("failing-cmd", ["false"])
        assert exc_info.value.label == "failing-cmd"
        assert exc_info.value.returncode == 1

    @pytest.mark.asyncio
    async def test_captures_stderr(self):
        with pytest.raises(CommandError) as exc_info:
            await run_or_fail_async("bad", ["sh", "-c", "echo oops >&2; exit 1"])
        assert "oops" in exc_info.value.stderr

    @pytest.mark.asyncio
    async def test_captures_stdout_on_failure(self):
        with pytest.raises(CommandError) as exc_info:
            await run_or_fail_async("bad", ["sh", "-c", "echo partial; exit 1"])
        assert "partial" in exc_info.value.stdout


class TestRunOrFailAsyncKwargs:
    @pytest.mark.asyncio
    async def test_check_kwarg_stripped(self):
        with pytest.raises(CommandError):
            await run_or_fail_async("label", ["false"], check=True)
