I'll start by reading the global rules and the round-1 review materials, then inspect the code and the fix diff.

Round 1 findings and the current source are next; I’ll read those and the fix diff before judging whether the blockers are actually gone.

I don’t have a shell here, so I’ll reconstruct the fix from the current sources and tests, and mark the exact `git diff` as unverified if I cannot recover it from the tree.

The round-1 blockers map to specific functions. Next I’ll read those implementations and the tests that claim to cover the fixes.

Independent round-2 review of dtv8 at `1aefb31` (merge `e83ab8b`). I read the current sources, tests, round-1 findings, and commit log. Exact `git diff 1aab630 HEAD` / `git diff 2c03818 HEAD` were not runnable here **[unverified]**; the on-disk code is what this verdict uses. Re-running the 548 tests, dry bench, a live `--ask --json` debate, and live `claude_cli` + bwrap are also **[unverified]**. Suite and dry-bench results are taken as given.

**Round-1 blockers**

- D8 `FrozenEncoder.start()` now runs on every `round()`, including a resume that starts at round ≥ 2 (`room.py:1282-1284`). `start()` is idempotent. Covered by `test_resume_past_round_one_still_decides`.
- Brainstorm: a full idea list uses `BUILD_FULL` and skips retry when `max_new == 0`. A retry ingests only a new reply object (`brainstorm.py:360-369`). Failed retries log no member `msg` (`room.py:1125-1128`, `1147-1149`).
- `--set` type-checks against the default, so `lang=False` becomes boolean false; bad values and unknown keys exit 2 (`cli.py:584-628`).
- Build isolation: non-`claude` CLI builders hide `claude_cli.ACCOUNTS`; secret paths are `resolve()`d; a bwrap that cannot start falls back with a warning (`runner.py:332-389`). Whether the installed `claude_cli` actually exports `ACCOUNTS`, and whether `run_command` accepts a `bwrap` argv, is **[unverified]**.
- An account with no probeable member is released by the clock after the stored time (`room.py:280-287`, `probe.py:34-38`). A still-running pause still holds. `pause_account()` returns early only while `time.time() < paused[acct]` (`room.py:335-336`), so an expired pause can be re-paused.

**Fixes: new defects**

No new default-path break showed up in the changed functions. Residual nits, none blocking `--ask` / `--consensus` / `--json`: `dtv8 doctor`’s stand-in `is_paused` still treats any kept expired row as paused (`doctor.py:206-213`), so a clock-released unprobeable CLI can look paused in doctor while a debate would seat it. `start()` is still tied to `round()`; a mid-round resume that never calls `round()` would leave D8 undecided, and `lang_frozen` is off by default.

**Default debate path and callers**

`--brainstorm`, `lang`, and `lang_frozen` stay off unless requested. `--json` still drops a null `brainstorm` field. `probe_paused` remains on by owner decision. `modelfiles.py` still replaces `cfg["agents"]` only when `<home>/models/` exists; that folder is absent here. Hands-on is on, so the CLI leader’s debate turn is a writing turn and goes through `isolate_build`. Default enabled writers are CLI (`grok`, Claude, `agy`). Local `qwen` has `tools: False`. Voices and DeepSeek are disabled in the built-in team. Live `~/.config/dtv8` and how the voice, phone, and trading callers invoke the team are **[unverified]**.

**Known limitation**

Voice (`claude_cli`) and API build turns still skip bubblewrap. API file tools stay in the project jail; API `run_command` is an unsandboxed shell (`workspace.py:370-381`). That gap does **not** have to block this release: it is off the default enabled writing path. Enabling a voice or API builder later would put that builder outside the sandbox.

VERDICT: PASS
