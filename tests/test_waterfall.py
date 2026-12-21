"""Waterfall: every step runs and reports, a failed need skips its dependents and still reports them, each log is kept, the verdict comes last."""

from pathlib import Path

from aethon_chassis import Waterfall


def test_every_step_runs_and_the_verdict_is_last(tmp_path, capsys):
    w = Waterfall("t", root=tmp_path)
    w.step("one", ["true"])
    w.step("two", ["false"])
    w.step("three", ["sh", "-c", "echo third; exit 3"])
    assert w.end() == 1
    out = capsys.readouterr().out
    assert (
        "✓ one" in out
        and "✗ two" in out
        and "✗ three" in out
        and "2 of 3 steps failed" in out
    )
    assert (
        (tmp_path / ".cache/drift/out/t/03-three.out").read_text().startswith("third")
    )


def test_needs_skips_dependents_and_reports_them(tmp_path, capsys):
    w = Waterfall("t", root=tmp_path)
    w.step("suite", ["false"])
    s = w.step("commit", ["true"], needs=("suite",))
    assert s.skipped and w.end() == 1 and "needs suite" in capsys.readouterr().out


def test_callable_step_and_green_thread(tmp_path, capsys):
    w = Waterfall("t", root=tmp_path)
    w.step("fn", lambda: print("hello"))
    assert w.end() == 0 and "all passed" in capsys.readouterr().out
    assert "hello" in (tmp_path / ".cache/drift/out/t/01-fn.out").read_text()


def test_callable_exception_is_the_log(tmp_path, capsys):
    w = Waterfall("t", root=tmp_path)
    w.step("boom", lambda: 1 / 0)
    assert (
        w.end() == 1
        and "ZeroDivisionError"
        in (tmp_path / ".cache/drift/out/t/01-boom.out").read_text()
    )


def test_adhoc_shape_is_refused_before_running(tmp_path, monkeypatch):
    brain = Path(__file__).resolve().parents[4] / "brain"
    w = Waterfall("t-adhoc", root=brain)
    s = w.step("raw docker", ["docker", "exec", "x", "true"])
    assert s.rc == 3 and "ad hoc -> docker" in (brain / s.log).read_text()
    assert w.step("the tool", ["true"]).rc == 0


def test_a_crashing_adhoc_check_is_its_own_failure_not_a_refusal(tmp_path, monkeypatch):
    fake = tmp_path / "brain" / "lib"
    fake.mkdir(parents=True)
    (fake / "adhoc_check.py").write_text("import sys; print('boom'); sys.exit(2)\n")
    monkeypatch.setenv("BRAIN_ROOT", str(tmp_path / "brain"))
    w = Waterfall("t-adhoc-crash", root=tmp_path / "brain")
    s = w.step("x", ["true"])
    log = (tmp_path / "brain" / s.log).read_text()
    assert (
        s.rc == 2
        and "the ad-hoc check itself failed (rc 2)" in log
        and "refused" not in log
    )
