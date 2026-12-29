### (1) Are Round-1 Blockers Fixed?

- **D8 `FrozenEncoder.start()` on resume (`dtv8/room.py`):** **Fixed.** Dropping `self.round_no == 1` ensures `self.compactor.start()` runs before `self.freeze_rounds()` when `--resume` starts at `round_no >= 2`. (`start()` internal idempotency and whether any non-`round()` resume path calls `freeze_rounds()` directly are `[unverified]`.)
- **Brainstorm full cap & failed retries (`dtv8/brainstorm.py`):** **Fixed.** When `more == 0`, `run()` uses `BUILD_FULL` (asking for no new ideas) and `_phase()` skips retries via `max_new != 0`. Retries now check object identity (`new is not None and new is not first`) on `_reply_entry()` (`kind == "msg"`, non-human), so system/rate-limit log lines cannot trigger duplicate ingestion of the first reply. (`Ledger.add_turn` still parsing `SAME:` when `max_new=0` is `[unverified]`.)
- **`--set` type validation (`dtv8/cli.py`):** **Fixed.** `_set_value()` checks `bool` before `(int, float)`, parses `False`/`no`/`off`/`0` to `False`, validates `(list, dict)` JSON values, and exits `2` on `stderr` via `_usage_exit()`.
- **Build isolation (`dtv8/runner.py`):** **Fixed.** `build_hidden_dirs()` hides `claude_cli.ACCOUNTS` when `Path(cmd[0]).name != "claude"`, resolves symlinks (`p.resolve()`) before mounting `--tmpfs`, and `_bwrap_starts()` tests `bwrap --dev-bind / / --die-with-parent -- true` once per binary, falling back with a warning on failure/timeout.
- **Unprobeable paused accounts (`dtv8/probe.py`, `dtv8/room.py`):** **Fixed.** `probeable()` requires `probe_cmd` whenever `debate_cmd` is set; once `time.time() >= until` and `prober.can_probe(acct)` is `False`, `Room.is_paused()` returns `False` so the clock releases the account. (`pause_account()`'s `time.time() < paused[acct]` check is `[unverified]` in code.)

### (2) New Bugs / Edge Cases Introduced (Non-Blocking)

- **`_set_value()` edge cases (`dtv8/cli.py`):**
  1. Fractional floats on `int` keys (e.g., `--set probe_cap=1.5`) return `float` `1.5` instead of exiting `2` (`num == int(num)` is `False`, returning `num`), risking `TypeError` in `range()`/slicing.
  2. `nan`/`inf` on `int` keys crashes `int(num)` with uncaught `ValueError`/`OverflowError` (exit `1` instead of `2`), and stores `NaN`/`inf` on `float` keys.
  3. On `str` defaults, `json.loads()` coerces `--set <str_key>=123` or `true` into `int`/`bool`.
- **`Prober.can_probe()` ignores `self.dropped` (`dtv8/probe.py`, `dtv8/room.py`):** `probe_paused()` passes `skip=set(self.dropped)` into `vehicle()`, whereas `is_paused()` calls `can_probe(acct)` without `skip`. If one account has both a dropped probeable member and an active unprobeable member, `vehicle()` skips probing while `is_paused()` stays `True` for that session. (Does not affect fresh one-shot CLI runs or uniform accounts.)
- **Isolation details (`dtv8/runner.py`):** `build_hidden_dirs()` reads `(a or {}).get("build_hide_dirs")` only (propagation from top-level `cfg["build_hide_dirs"]` is `[unverified]`), omits `.expanduser()` on `claude_cli.ACCOUNTS` (`[unverified]`), and hides directories only (`r.is_dir()`), not standalone secret files. Also `[unverified]` in truncated `_run_cli_once()` (lines 397+) that `isolate_build()` runs *after* line 394's `Path(cmd[0]).name == "grok"` `--prompt-file` check rather than inside `build_command()`.

### (3) Callers Check (`--ask` / `--consensus` / `--json`) & Known Limitation

- **Known limitation (`voice`/`claude_cli` and `API` builds not wrapped in `bwrap`):** **Does NOT block.**
  1. The four switching callers (voice assistant, phone assistant, two trading bots) use the read-only debate path (`--ask`/`--consensus`/`--json`), not build turns.
  2. `bwrap` isolation is best-effort defense-in-depth in `dtv8` (missing/unstartable `bwrap` warns and runs unisolated; 1 test—likely real `bwrap` `[unverified]`—is skipped here). Blocking `dtv8` keeps `dtv7`, which lacks `bwrap` isolation for *all* builders. (`API` members spawn no CLI shell unless local build tools exist `[unverified]`; add a warning or `bwrap` hook for `voice` builds in a follow-up.)
- **Other caller checks `[unverified]` from message alone:** `--json`/`--ask`/`--consensus` schema parity with `dtv7`, and project-lock contention (`room.close() # releases the project lock`) under simultaneous calls from the trading bots and assistants. With 548 passing tests, dry bench exit `0`, and `dtv7` kept for rollback, none block release.

VERDICT: PASS
