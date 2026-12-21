"""The one logging pattern (Bazel --keep_going); every argv step is checked against lib/adoption.yaml first and an ad-hoc shape is refused (rc 3) and named, `caller` being the script whose homes apply: a Waterfall(name) runs every step to the end whatever failed before (a step whose `needs` did not pass is skipped and still reported, as Bazel treats the dependents of a failed target), keeps each step's whole output under <root>/.cache/drift/out/<name>/<n>-<label>.out, prints one row per step and gives one verdict at end(); brain/lib/waterfall.sh (bash) and brain/pipeline/workflows/lib/waterfall.js (the workflows) are its bridges, same rows, same log layout, same exit rule."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass
class Step:
    label: str
    rc: int
    ms: int
    log: str
    skipped: bool = False


@dataclass
class Waterfall:
    name: str
    root: Path = field(default_factory=lambda: Path(os.environ.get("BRAIN_ROOT") or os.path.expanduser("~/aethon/brain")))
    steps: list[Step] = field(default_factory=list)
    caller: str = ""

    @property
    def dir(self) -> Path:
        d = self.root / ".cache" / "drift" / "out" / self.name
        d.mkdir(parents=True, exist_ok=True)
        return d

    def _log(self, label: str) -> Path:
        slug = re.sub(r"[^A-Za-z0-9]+", "-", label).strip("-")[:48]
        return self.dir / f"{len(self.steps) + 1:02d}-{slug}.out"

    def ok(self, label: str) -> bool:
        return any(s.label == label and s.rc == 0 and not s.skipped for s in self.steps)

    def step(self, label: str, cmd: list[str] | Callable[[], int], *, needs: tuple[str, ...] = (), tail: int = 12, **run_kwargs) -> Step:
        log = self._log(label)
        missing = [n for n in needs if not self.ok(n)]
        if missing:
            log.write_text(f"skipped: needs {', '.join(missing)}\n")
            s = Step(label, 1, 0, str(log.relative_to(self.root)), skipped=True)
            self.steps.append(s)
            print(f"  - {label:<44}       (needs {', '.join(missing)})", flush=True)
            return s
        t0 = time.monotonic()
        with open(log, "w") as fh:
            if callable(cmd):
                import contextlib
                with contextlib.redirect_stdout(fh), contextlib.redirect_stderr(fh):
                    try:
                        rc = int(cmd() or 0)
                    except Exception as e:  # noqa: BLE001 -- the step's exception is its log and its rc; the thread goes on (log_and_reraise would end the waterfall)
                        print(f"{type(e).__name__}: {e}")
                        rc = 1
            else:
                verdict = subprocess.run([sys.executable, str(Path(os.environ.get("BRAIN_ROOT") or os.path.expanduser("~/aethon/brain")) / "lib" / "adhoc_check.py"), self.caller, "--", *map(str, cmd)], capture_output=True, text=True)  # deliberate-suppress: the verdict is the rc
                if verdict.returncode == 3:
                    fh.write("refused before running: the command is an ad-hoc shape (rules/one-way-per-lib.md)\n" + verdict.stdout)
                    rc = 3
                elif verdict.returncode:
                    fh.write(f"the ad-hoc check itself failed (rc {verdict.returncode}), so the step did not run\n" + verdict.stdout + verdict.stderr)
                    rc = verdict.returncode
                else:
                    rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, **run_kwargs).returncode  # deliberate-suppress: the rc is the step's verdict; its whole output is the log
        s = Step(label, rc, int((time.monotonic() - t0) * 1000), str(log.relative_to(self.root)))
        self.steps.append(s)
        print(f"  {'✓' if rc == 0 else '✗'} {label:<44} {s.ms:>6}ms  {s.log}", flush=True)
        if rc != 0:
            lines = log.read_text().splitlines()[-tail:]
            print("\n".join(f"      {line}" for line in lines), flush=True)
        return s

    def failed(self) -> list[Step]:
        return [s for s in self.steps if s.rc != 0]

    def end(self) -> int:
        bad = self.failed()
        if not bad:
            print(f"\n  {self.name}: {len(self.steps)} steps, all passed", flush=True)
            return 0
        print(f"\n  {self.name}: {len(bad)} of {len(self.steps)} steps failed", flush=True)
        for s in bad:
            print(f"    {'-' if s.skipped else '✗'} {s.label}  rc={s.rc}  {s.log}", flush=True)
        return 1
