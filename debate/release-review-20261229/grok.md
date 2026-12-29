I'll review dtv8 as an independent release reviewer: first the repo layout, the specified diff, and the default debate path.

I'll inspect the source, tests, and git history next so the default debate path and the claimed-off features can be compared against the baseline.

The review window starts at `2c03818`. I'll recover that baseline from git objects and read the current default-path code.

Independent review of `dtv8` at `1aab630` against baseline `2c03818`. I could not run `git diff` (read-only tools only), so the patch itself is reconstructed from the tree, git log, and a dtv7 comparison. Suite counts, dry bench, and the live brainstorm run are taken as given.

**1. Default debate path**

`--brainstorm`, `--set`, `lang`, and `lang_frozen` stay off unless requested. `--json` still drops a null `brainstorm` field. Debate exit codes and the `transcript:` line are unchanged. Saved debate state does not add `brainstorm_turns` unless brainstorm ran.

The default path is **not** the same debate room as dtv7 / `2c03818`:

- `probe_paused` defaults **true**. After a stored reset time, `is_paused()` stays true until a live probe succeeds (`room.py` ~273–282). dtv7 lifted the pause on the clock. `dtv8 gate` now probes before answering. A required member whose reset has passed can keep `gate` at exit 4 and one-shot preflight at exit 2 if the probe fails or times out (30s).
- Live `~/.config/dtv8/accounts_out.json` already holds **expired** pauses for `claude-fable` and DeepSeek. The next default run will probe those accounts. Live `config.json` has no `probe_cmd`; load-time backfill covers known CLIs, not a proof the probes succeed.
- `catchup` defaults **true**. Round 1 is unchanged; round 2+ adds a catch-up block when a member missed a round.
- `hands_on` is true, so the leader’s debate turns are writing turns. Those turns, and `--build`, now run under `bwrap` because `/usr/bin/bwrap` is present.

CLI flags, `--json` keys, and debate sidecars look drop-in. Seating, probes, prompts, and gate/preflight exits do not.

**2. Safety**

Keys are still read into memory and not printed. `lang` off does not import D8 into prompts. Brainstorm calls are `readonly`. Talk-turn agy denies are still filled in memory (live gemini settings on disk still allow `read_file(/)` with no deny list).

Build sandboxing is incomplete. `isolate_build` tmpfs-hides `SECRET_DIRS` only. Claude logins live under `claude_cli` (`HOME/accounts`, here `~/swhouse/libs/claude_cli/accounts`), which is not in that list. A hands-on or build shell can still read those folders. agy builds still use `--dangerously-skip-permissions`; the sandbox is the remaining control.

No new outbound HTTP on the default debate path. `dtv8 team pick` is a new localhost server (Host + token checks). Probe traffic is extra member CLI/API calls, on by default when anyone is paused.

`dtv8/*.py` has no secrets. `config.py` comments and `decisions.md` still carry the owner’s name / a login handle (the latter is outside the stated diff).

**3. Bugs that block release**

1. Default-on fail-closed probing changes pause lifetime and can change `gate` / preflight exit codes versus dtv7 after a reset the clock would have honored.
2. Default hands-on/build execution now depends on `bwrap`. `isolate_build` wraps whenever `bwrap` is on `PATH` and does not fall back if `bwrap` cannot start. Live default debate/build under that wrap was not part of the evidence given.
3. The build sandbox does not hide the real Claude account directories.

`--set lang=False` stores the string `"False"` (truthy); that only matters when `--set` is used. Brainstorm `--resume` is refused on purpose.

[unverified] exact `git diff 2c03818 HEAD`; re-running the 540 tests; dry bench; live default `--ask --json` debate; live hands-on/build under `bwrap`; how the voice, phone, and trading callers invoke the team.

VERDICT: FAIL (1) default-on fail-closed probes change pause lifetime and can change gate/preflight exit codes vs dtv7; (2) default hands-on/build turns now require working bwrap with no start-failure fallback, and live debate/build under that wrap is unverified; (3) build sandbox does not hide claude_cli account folders)
