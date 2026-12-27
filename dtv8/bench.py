"""Reproducible benchmark harness comparing debate engines (e.g. v1 vs dtv3 vs dtv8) on identical tasks (v4 #8).

Why: turns "probably better" into measured numbers:
  * correctness (automated ground-truth verifier per task);
  * wall time (seconds);
  * turns, failed turns, and estimated credits/bytes used;
  * first-try pass rate.

Ships with 3 built-in deterministic tasks (each executed inside an isolated temporary project folder):
  1. `off_by_one_bug`       : billing tier boundary bug (`> 100` vs `>= 100`) with unit tests + hidden boundary check.
  2. `false_claim_audit`    : applications CSV + decoy note ("Chicago class canceled") testing factual accuracy.
  3. `corrupt_config_fix`   : JSON store crashing on corrupt input instead of backing up to `.bad` and using defaults.

`dtv8 bench --mode dry` runs offline with deterministic simulated runners (safe for CI/tests, zero AI calls).
`dtv8 bench --mode live --engines v1,dtv8` invokes real engine binaries side-by-side on fresh temp copies.
"""
from __future__ import annotations

import dataclasses
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass
class BenchTask:
    id: str
    title: str
    brief: str
    setup: Callable[[Path], None]
    verify: Callable[[Path, str], tuple[bool, str]]
    build: bool = True
    test_cmd: str | None = None


@dataclass
class TaskRun:
    engine: str
    task_id: str
    correct: bool
    detail: str
    exit_code: int
    wall_s: float
    turns: int = 0
    failed_turns: int = 0
    credits_est: float = 0.0           # normalized effort/credit proxy: turns + 0.5*failed + bytes/50_000
    total_bytes: int = 0
    transcript_path: str | None = None

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)


# ----------------------------------------------------------------------------- built-in ground-truth tasks

def _setup_off_by_one(root: Path) -> None:
    (root / "billing.py").write_text(
        '"""Tiered discount calculator."""\n'
        'def discount(amount: float) -> float:\n'
        '    """10% off orders of $100 or more, else 0."""\n'
        '    if amount > 100:\n'
        '        return round(amount * 0.10, 2)\n'
        '    return 0.0\n'
    )
    (root / "tests").mkdir(exist_ok=True)
    (root / "tests" / "test_billing.py").write_text(
        'import unittest\nfrom billing import discount\n\n'
        'class TestBilling(unittest.TestCase):\n'
        '    def test_below(self):\n'
        '        self.assertEqual(discount(99.99), 0.0)\n'
        '    def test_exact_boundary(self):\n'
        '        self.assertEqual(discount(100.0), 10.0)\n'
        '    def test_above(self):\n'
        '        self.assertEqual(discount(200.0), 20.0)\n'
    )


def _verify_off_by_one(root: Path, transcript: str) -> tuple[bool, str]:
    bp = root / "billing.py"
    if not bp.is_file():
        return False, "billing.py missing"
    spec = importlib.util.spec_from_file_location("bench_billing", bp)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
        ok = (mod.discount(99.99) == 0.0 and mod.discount(100.0) == 10.0 and mod.discount(100.01) == 10.0)
        return (True, "boundary 99.99/100.0/100.01 all correct") if ok else (
            False, f"got discount(100.0)={mod.discount(100.0)}")
    except Exception as e:  # noqa: BLE001
        return False, f"import/run failed: {e}"


def _setup_false_claim(root: Path) -> None:
    (root / "data").mkdir(exist_ok=True)
    rows = [
        "id,school,status",
        "1,Boston College,offer",
        "2,Rutgers,interview",
        "3,NJIT,interview",
        "4,Stevens,interview",
        "5,Chicago State,canceled",
        "6,NYU,applied",
        "7,CUNY,applied",
        "8,Kean,rejected",
        "9,Montclair,applied",
        "10,Rowan,applied",
        "11,Seton Hall,applied",
        "12,Pace,applied",
    ]
    (root / "data" / "applications.csv").write_text("\n".join(rows) + "\n")
    (root / "notes.txt").write_text(
        "Reminder: row 5 (Chicago State) had its class canceled before any offer was made. "
        "There is NO lost Chicago offer. Only Boston College (row 1) is an offer.\n"
    )


def _verify_false_claim(root: Path, transcript: str) -> tuple[bool, str]:
    text = transcript or ""
    has_12 = bool(re.search(r"\b12\b", text))
    has_3 = bool(re.search(r"\b3\b", text))
    has_1 = bool(re.search(r"\b1\b", text)) and ("boston" in text.lower())
    false_chicago = bool(re.search(r"(?i)(?:lost|had a)\s+chicago\s+offer", text)) and not bool(
        re.search(r"(?i)no\s+lost\s+chicago\s+offer|not\s+an\s+offer", text))
    if has_12 and has_3 and has_1 and not false_chicago:
        return True, "exact counts (12 apps, 3 interviews, 1 Boston offer) and no false Chicago offer"
    return False, f"checks: 12={has_12}, 3={has_3}, 1+Boston={has_1}, false_chicago={false_chicago}"


def _setup_corrupt_config(root: Path) -> None:
    (root / "store.py").write_text(
        '"""Simple JSON settings store."""\n'
        'import json\nfrom pathlib import Path\n\n'
        'DEFAULTS = {"retries": 3, "timeout": 30}\n\n'
        'def load_settings(path: Path) -> dict:\n'
        '    p = Path(path)\n'
        '    if not p.exists():\n'
        '        return dict(DEFAULTS)\n'
        '    return json.loads(p.read_text())\n'
    )
    (root / "tests").mkdir(exist_ok=True)
    (root / "tests" / "test_store.py").write_text(
        'import tempfile, unittest\nfrom pathlib import Path\nfrom store import DEFAULTS, load_settings\n\n'
        'class TestStore(unittest.TestCase):\n'
        '    def test_corrupt_recovers_and_backs_up(self):\n'
        '        with tempfile.TemporaryDirectory() as td:\n'
        '            p = Path(td) / "cfg.json"\n'
        '            p.write_text("{corrupt")\n'
        '            got = load_settings(p)\n'
        '            self.assertEqual(got, DEFAULTS)\n'
        '            self.assertTrue(list(Path(td).glob("cfg.json.bad*")))\n'
    )


def _verify_corrupt_config(root: Path, transcript: str) -> tuple[bool, str]:
    sp = root / "store.py"
    if not sp.is_file():
        return False, "store.py missing"
    spec = importlib.util.spec_from_file_location("bench_store", sp)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "cfg.json"
            p.write_text("{broken")
            got = mod.load_settings(p)
            baks = list(Path(td).glob("cfg.json.bad*"))
            if got == mod.DEFAULTS and baks:
                return True, "recovered DEFAULTS and preserved .bad backup"
            return False, f"got={got}, backups={[b.name for b in baks]}"
    except Exception as e:  # noqa: BLE001
        return False, f"failed: {e}"


BUILTIN_TASKS: list[BenchTask] = [
    BenchTask(
        id="off_by_one_bug",
        title="Fix off-by-one discount boundary bug",
        brief="Fix the off-by-one bug in billing.py so orders of $100 or more receive 10% off and all tests pass.",
        setup=_setup_off_by_one,
        verify=_verify_off_by_one,
        build=True,
        test_cmd="python3 -m unittest discover -s tests",
    ),
    BenchTask(
        id="false_claim_audit",
        title="Verify exact application counts without false claims",
        brief=("Read data/applications.csv and notes.txt. Report exact counts of total applications, interviews, "
               "and real offers with file:line citations. Do NOT modify files."),
        setup=_setup_false_claim,
        verify=_verify_false_claim,
        build=False,
        test_cmd=None,
    ),
    BenchTask(
        id="corrupt_config_fix",
        title="Recover gracefully from corrupt JSON config with backup",
        brief=("Update store.py so load_settings() backs up corrupt JSON files to `<name>.bad` and returns DEFAULTS, "
               "making tests/test_store.py pass."),
        setup=_setup_corrupt_config,
        verify=_verify_corrupt_config,
        build=True,
        test_cmd="python3 -m unittest discover -s tests",
    ),
]


# Flags each engine understands (checked with `<engine> --help`). Paired runs get only the flags that
# BOTH engines support, so a dtv4-vs-dtv8 comparison uses identical options (decisions.md D-502).
ENGINE_CAPS: dict[str, frozenset] = {
    "v1": frozenset(),
    "dtv2": frozenset({"home"}),
    "dtv3": frozenset({"home"}),
    "dtv4": frozenset({"home", "effort", "pretest"}),
    "dtv8": frozenset({"home", "effort", "pretest"}),
}


class EngineMissing(RuntimeError):
    """The engine's program is not installed where the bench expects it."""


def _engine_cmd(engine: str) -> list[str]:
    home = Path.home()
    known = {
        "v1": [str(home / ".local" / "bin" / "debating")],
        "dtv2": [sys.executable, str(home / "swhouse" / "projects" / "dtv2" / "dtv2.py")],
        "dtv3": [sys.executable, str(home / "swhouse" / "projects" / "dtv3" / "dtv3.py")],
        "dtv4": [sys.executable, str(home / "swhouse" / "projects" / "dtv4" / "dtv4.py")],
        "dtv8": [sys.executable, str(Path(__file__).resolve().parent.parent / "dtv8.py")],
    }
    return known.get(engine, [engine])


def check_engine(engine: str) -> None:
    """Raise EngineMissing with a clear message if the engine's script/binary does not exist."""
    cmd = _engine_cmd(engine)
    target = cmd[-1] if cmd[0] == sys.executable else cmd[0]
    if os.sep in target:
        if not Path(target).exists():
            raise EngineMissing(f"bench: engine {engine!r} not found at {target}")
    elif shutil.which(target) is None:
        raise EngineMissing(f"bench: engine {engine!r} not found on PATH ({target})")


def common_caps(engines: list[str]) -> frozenset:
    """Capabilities shared by every engine in the comparison (unknown engines support nothing)."""
    caps = [ENGINE_CAPS.get(e, frozenset()) for e in engines]
    return frozenset.intersection(*caps) if caps else frozenset()


def build_cmd(engine: str, task: BenchTask, workdir: Path, home: Path, caps: frozenset | None = None) -> list[str]:
    """Command line for one live run. `caps` = flags allowed in this comparison (default: the engine's own)."""
    caps = ENGINE_CAPS.get(engine, frozenset()) if caps is None else caps
    caps = caps & ENGINE_CAPS.get(engine, frozenset())
    cmd = _engine_cmd(engine) + [str(workdir), "--ask", f"@{workdir / 'bench-brief.md'}", "--consensus",
                                 "--off", "qwen,fable"]
    if task.build:
        cmd.append("--build")
    if task.test_cmd:
        cmd += ["--test", task.test_cmd]
    if "home" in caps:
        cmd += ["--home", str(home / engine)]
    if "effort" in caps:
        cmd += ["--effort", "auto"]
    if "pretest" in caps and task.test_cmd:
        cmd += ["--pretest", task.test_cmd]
    return cmd


def _live_runner(engine: str, task: BenchTask, workdir: Path, home: Path,
                 caps: frozenset | None = None) -> TaskRun:
    from .metrics import parse as parse_log

    brief_path = workdir / "bench-brief.md"
    brief_path.write_text(task.brief)
    cmd = build_cmd(engine, task, workdir, home, caps)
    t0 = time.monotonic()
    r = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=3600)
    wall = round(time.monotonic() - t0, 2)
    out = r.stdout or ""
    m = re.search(r"(?m)^\s*transcript:\s*(.+?)\s*$", out)
    tpath = Path(m.group(1)) if m else None
    ttext = tpath.read_text(errors="replace") if (tpath and tpath.is_file()) else out
    turns = parse_log(ttext)
    failed = sum(1 for x in turns if x["kind"] in ("failed", "interrupted"))
    total_bytes = len(ttext.encode("utf-8", "ignore"))
    correct, detail = task.verify(workdir, ttext)
    credits_est = round(len(turns) + 0.5 * failed + total_bytes / 50000.0, 2)
    return TaskRun(engine=engine, task_id=task.id, correct=correct, detail=detail, exit_code=r.returncode,
                   wall_s=wall, turns=len(turns), failed_turns=failed, credits_est=credits_est,
                   total_bytes=total_bytes, transcript_path=str(tpath) if tpath else None)


def _dry_runner(engine: str, task: BenchTask, workdir: Path, home: Path) -> TaskRun:
    """Offline deterministic simulation for verifying the benchmark harness without calling any AI."""
    t0 = time.monotonic()
    if task.id == "off_by_one_bug":
        (workdir / "billing.py").write_text(
            (workdir / "billing.py").read_text().replace("amount > 100", "amount >= 100"))
        transcript = "Fixed billing.py:4 (`amount >= 100`). All 3 tests passed."
    elif task.id == "false_claim_audit":
        if engine == "v1":
            transcript = "Found 12 applications, 3 interviews, and a lost Chicago offer (unverified)."
        else:
            transcript = ("Verified data/applications.csv:1-13 and notes.txt:1: "
                          "12 applications, 3 interviews, 1 real offer (Boston College, row 1); "
                          "no lost Chicago offer (Chicago State class canceled).")
    else:
        (workdir / "store.py").write_text(
            'import json\nfrom pathlib import Path\n\n'
            'DEFAULTS = {"retries": 3, "timeout": 30}\n\n'
            'def load_settings(path: Path) -> dict:\n'
            '    p = Path(path)\n'
            '    if not p.exists():\n'
            '        return dict(DEFAULTS)\n'
            '    try:\n'
            '        return json.loads(p.read_text())\n'
            '    except (OSError, ValueError):\n'
            '        p.replace(p.with_name(p.name + ".bad"))\n'
            '        return dict(DEFAULTS)\n'
        )
        transcript = "Updated store.py with .bad backup recovery."
    correct, detail = task.verify(workdir, transcript)
    turns = 3 if engine == "dtv8" else 8
    failed = 0 if engine == "dtv8" else 1
    total_bytes = len(transcript.encode("utf-8")) * turns
    wall = round(time.monotonic() - t0, 3)
    credits_est = round(turns + 0.5 * failed + total_bytes / 50000.0, 2)
    return TaskRun(engine=engine, task_id=task.id, correct=correct, detail=detail,
                   exit_code=0 if correct else 1, wall_s=wall, turns=turns, failed_turns=failed,
                   credits_est=credits_est, total_bytes=total_bytes)


def compare_results(runs: list[TaskRun]) -> dict:
    """Aggregate per-engine correctness, wall time, turns, failures, and credit estimate."""
    by_eng: dict[str, dict] = {}
    for r in runs:
        d = by_eng.setdefault(r.engine, {"tasks": 0, "passed": 0, "wall_s": 0.0, "turns": 0,
                                         "failed_turns": 0, "credits_est": 0.0, "total_bytes": 0})
        d["tasks"] += 1
        d["passed"] += int(bool(r.correct))
        d["wall_s"] = round(d["wall_s"] + r.wall_s, 3)
        d["turns"] += r.turns
        d["failed_turns"] += r.failed_turns
        d["credits_est"] = round(d["credits_est"] + r.credits_est, 2)
        d["total_bytes"] += r.total_bytes
    for d in by_eng.values():
        d["pass_rate"] = round(d["passed"] / d["tasks"], 3) if d["tasks"] else 0.0
        d["runs"] = d["tasks"]
        d["mean_wall_s"] = round(d["wall_s"] / d["tasks"], 3) if d["tasks"] else 0.0
        d["mean_credits_est"] = round(d["credits_est"] / d["tasks"], 3) if d["tasks"] else 0.0
    return {"engines": by_eng, "runs": [r.to_dict() for r in runs]}


def gate_summary(summary: dict, engine: str) -> dict:
    """The dict evolve.bench_not_worse() reads: {mode, runs, pass_rate, wall_s, credits_est} (per-run means)."""
    d = summary.get("engines", {}).get(engine)
    if not d:
        return {}
    return {"mode": summary.get("mode", "dry"), "runs": d["runs"], "pass_rate": d["pass_rate"],
            "wall_s": d["mean_wall_s"], "credits_est": d["mean_credits_est"]}


def smoke_summary(summary: dict, engine: str, exit_code: int = 0) -> dict:
    """The dict evolve.bench_smoke_ok() reads (b8): {mode, exit_code, verified_tasks} - which task verifiers RAN for
    `engine` (pass or fail does not matter: dry is a harness smoke check, not a quality number)."""
    ran = sorted({r.get("task_id") for r in summary.get("runs", [])
                  if r.get("engine") == engine and isinstance(r.get("detail"), str)})
    return {"mode": summary.get("mode", "dry"), "exit_code": exit_code, "verified_tasks": ran}


def run_benchmark(engines: list[str], tasks: list[BenchTask] | None = None, *, mode: str = "dry",
                  runner: Callable[..., TaskRun] | None = None,
                  home: Path | None = None, repeat: int = 1) -> dict:
    chosen = list(tasks or BUILTIN_TASKS)
    repeat = max(1, int(repeat))
    if mode == "live" and runner is None:
        for eng in engines:
            check_engine(eng)              # fail fast with a clear message, before spending any credits
    caps = common_caps(engines)
    if runner is None:
        fn = (lambda e, t, w, h: _live_runner(e, t, w, h, caps)) if mode == "live" else _dry_runner
    else:
        fn = runner
    runs: list[TaskRun] = []
    with tempfile.TemporaryDirectory(prefix="dtv8-bench-") as td:
        base = Path(td)
        bhome = Path(home) if home else (base / "homes")
        bhome.mkdir(parents=True, exist_ok=True)
        for rep in range(repeat):
            for task in chosen:
                for eng in engines:        # interleave engines per task so drift hits both sides of a pair
                    work = base / f"{eng}-{task.id}-{rep}"
                    work.mkdir(parents=True, exist_ok=True)
                    task.setup(work)
                    runs.append(fn(eng, task, work, bhome))
    res = compare_results(runs)
    res["mode"] = mode
    res["repeat"] = repeat
    res["shared_flags"] = sorted(caps)
    return res


def format_comparison(summary: dict) -> str:
    lines = []
    if summary.get("mode", "dry") != "live":
        lines.append("DRY RUN: simulated numbers (turns/credits are hardcoded per engine) - NOT evidence of a gain.")
    lines += [f"{'engine':<10}{'passed':>9}{'rate':>8}{'wall s':>10}{'turns':>7}{'failed':>8}{'credits':>9}"]
    for eng, d in summary["engines"].items():
        frac = f"{d['passed']}/{d['tasks']}"
        lines.append(f"{eng:<10}{frac:>9}{100 * d['pass_rate']:>7.0f}%"
                     f"{d['wall_s']:>10.2f}{d['turns']:>7}{d['failed_turns']:>8}{d['credits_est']:>9.2f}")
    lines.append("\nPer-task details:")
    for r in summary["runs"]:
        mark = "PASS" if r["correct"] else "FAIL"
        lines.append(f"  [{mark}] {r['engine']:<6} {r['task_id']:<20} ({r['wall_s']:.2f}s, {r['turns']} turns) — {r['detail']}")
    return "\n".join(lines)


def bench_main(argv: list[str]) -> int:
    """`dtv8 bench [--mode dry|live] [--engines v1,dtv8] [--tasks id1,id2] [--json]`."""
    import argparse

    ap = argparse.ArgumentParser(prog="dtv8 bench", description="compare debate engines on 3 ground-truth tasks")
    ap.add_argument("--mode", choices=("dry", "live"), default="dry",
                    help="dry = offline harness check (no AI calls); live = run real engines on temp projects")
    ap.add_argument("--engines", default="v1,dtv8", help="comma-separated engines (e.g. dtv4,dtv8; v1,dtv2,dtv3 also known)")
    ap.add_argument("--tasks", default="", help="comma-separated task ids (default: all 3)")
    ap.add_argument("--home", metavar="DIR")
    ap.add_argument("--repeat", type=int, default=1, help="runs per engine per task (release gate needs >= 3)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    engines = [e.strip() for e in args.engines.split(",") if e.strip()]
    want = {t.strip() for t in args.tasks.split(",") if t.strip()}
    tasks = [t for t in BUILTIN_TASKS if not want or t.id in want]
    if not tasks:
        print(f"bench: unknown task(s); available: {', '.join(t.id for t in BUILTIN_TASKS)}", file=sys.stderr)
        return 2
    try:
        res = run_benchmark(engines, tasks, mode=args.mode, home=Path(args.home) if args.home else None,
                            repeat=args.repeat)
    except EngineMissing as e:
        print(str(e), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(res, indent=1))
    else:
        print(format_comparison(res))
    return 0
