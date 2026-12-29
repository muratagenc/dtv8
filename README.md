# dtv8 — the debate team, version 5 (5.0.0-dev)

`dtv8` is the upgraded debate room built on top of `dtv3` (keeping live `debating` v1, `dtv2`, and `dtv3` completely untouched). You ask a question or give a task; your AI models (Claude Opus/Sonnet/Haiku, Claude Code, Gemini, DeepSeek, …) debate it, check the facts, agree on a plan, build it, verify it independently, and test it.

It is a **100% drop-in replacement** for `debating` (v1), `dtv2`, and `dtv3`: the same flags, the same exit codes (`0`/`1`/`2`), the same `transcript: <path>` line, and the same transcript format so the All Bots Control Center (`sharedlib/hub.py`) and v1/v2/v3 `metrics` tools keep working without changes.

## What's new in `dtv8` (all 8 upgrades)

| # | Problem seen in `dtv3` | Fixed in `dtv8` |
|---|---|---|
| **1** | Retried Opus at every step (debate, plan, build, review) even after `claude_cli` said `"All Claude accounts are out of usage ... resets 1:12am (Dec 17)"`. | `limits.py` now recognizes `"out of usage"` / `"hit its limit"` and trailing `(Dec 17)` dates. `usage.py` remembers paused accounts across steps AND across runs (`~/.config/dtv8/accounts_out.json`), peeks at `claude_cli`'s pool up front, and routes reviews straight to an available member. Manage with `dtv8 usage [clear]`. |
| **2** | Started debating even when all Claude accounts were out and failed halfway through. | `preflight.py` checks leader, builder, and reviewer availability before Round 1. Prints clear warnings, waits once up front when `--wait-on-limit` is set, or stops cleanly with exit `2` (`--preflight-strict`) before burning credits. |
| **3** | Measured speed and failures, not whether the advice and builds were actually right. | `quality.py` tracks first-try build pass rate, fix loops needed, citation rate, and verified vs. refuted claims in `~/.config/dtv8/quality.jsonl`. Inspect with `dtv8 quality`, grade claims with `dtv8 quality grade`, and surface accuracy to the leader/reviewer picker with `--quality-weights`. |
| **4** | Unverified numbers and false claims (like a "lost Chicago offer") slipped into plans. | Every prompt now requires `file:line` or command output for numeric/code claims (or an explicit `[hypothesis]`/`[unverified]` tag). `evidence.py` flags uncited claims automatically, and `--fact-check` runs a dedicated read-only check before consensus. |
| **5** | For bugs, the team argued first and only ran tests afterward. | `--pretest CMD` (or `--repro CMD`, or `--pretest auto` to reuse `--test`) runs the failing command BEFORE Round 1 and pins the real output in front of every member. |
| **6** | A small fix used all 8 members and multiple rounds, burning credits. | `--effort small\|medium\|full\|auto` scales team size and rounds to the task (`small` = 2–3 members, 1 round; `medium` = 4–5 members, 2 rounds; `full` = whole team; `auto` classifies the brief automatically while always keeping the leader and a non-Claude critic). |
| **7** | A 1-hour debate showed nothing in the All Bots console until it finished. | `progress.py` writes live status to `~/.config/dtv8/progress.json` (`"tradebot4: round 2 of 2, gemini speaking, 23 min"`), readable via `dtv8 status` and compatible with `sharedlib.progress`. `--notify` sends a phone alert when finished (and an urgent alert if human input is needed). |
| **8** | No objective way to compare versions on the same tasks. | `dtv8 bench` runs 3 built-in ground-truth tasks (`off_by_one_bug`, `false_claim_audit`, `corrupt_config_fix`) in isolated temp folders and compares correctness, wall time, turns, failures, and estimated credits (`--mode dry` offline or `--mode live --engines v1,dtv8`). |
| **9** | Models went stale, retired models stayed broken, and new free models weren't added. | `models.py` checks `agy`, OpenAI-compatible APIs, and local Ollama: upgrades compatible models in the same family/tier, adds newly available `$0` free models (within HW memory limits), replaces or disables models no longer available, backs up `config.json`, and supports instant `dtv8 models rollback`. |
| **10** | Moving to a stronger PC (better CPU/RAM/GPU/NPU/TPU) didn't adapt the team or evolve the codebase. | `hardware.py` + `evolve.py` detect CPU/RAM/GPU/NPU/TPU upgrades and run a weekly HW/SW engineer self-evolution cycle (`dtv8 evolve check\|run\|schedule`): audits hardware, models, AST code hotspots, and quality metrics, then builds the next optimal `dtvX` in a separate folder without touching older versions. |

## Everyday use

```bash
# Interactive room (type /help for commands including /preflight, /usage, /factcheck, /pretest, /quality, /effort)
python3 ~/dtv8/dtv8.py ~/myproject

# Full one-shot with v4 upgrades
python3 ~/dtv8/dtv8.py ~/myproject \
  --ask @brief.md --pretest auto --rounds 2 --fact-check --consensus \
  --build --verify-strict --max-fix-loops 2 --test "python3 -m unittest discover -s tests" \
  --effort auto --quality-weights --notify --off qwen,fable --wait-on-limit

# Quick small fix (2-3 members, 1 round)
python3 ~/dtv8/dtv8.py ~/myproject \
  --ask "Fix the typo in README.md" --effort small --consensus --build
```

Optional shortcut (does **not** touch live `debating` or `dtv3`):
```bash
ln -s ~/dtv8/dtv8.py ~/.local/bin/dtv8
```

### Subcommands

| Command | What it does |
|---|---|
| `dtv8 status [--json]` | Live one-line progress of the running or latest debate (`"proj: round 2 of 2, gemini speaking, 23 min"`). |
| `dtv8 usage [show\|clear [acct]\|probe [acct\|--all]]` | Show or clear remembered out-of-usage account pauses, or probe them now with one tiny real call (b0.1: a paused account is also probed automatically each round, every `probe_interval` s, at most `probe_cap` times per run; the model's answer, not the clock, lifts a pause). |
| `dtv8 quality [--json]` | Per-member accuracy, citation rate, first-try build rate, and composite reliability score. |
| `dtv8 quality grade <session> <member> --true N --false M` | Record how many claims turned out true/false when you checked them. |
| `dtv8 bench [--mode dry\|live] [--engines dtv4,dtv8] [--repeat N]` | Compare engines head-to-head on 3 ground-truth benchmark tasks. |
| `dtv8 models [check\|upgrade\|pull\|rollback]` | Upgrade compatible models, add new free models, auto-find & pull diverse local Ollama models fitting your HW & disk, replace/disable retired models, or undo. |
| `dtv8 hw [--json]` | Show detected CPU/RAM/GPU/NPU/TPU profile and hardware-matched tuning. |
| `dtv8 dashboard [text\|html\|json\|serve] [--port 8774]` | Show or serve the PC hardware summary + online/paused/offline models & current roles dashboard (also wired into All Bots `/panel/debate`). |
| `dtv8 evolve [check\|run\|schedule [install\|remove\|status]]` | Weekly HW/SW engineer self-evolution engine (creates next `dtvX` in a separate folder). |
| `dtv8 metrics [--home DIR] [--json] [log.md ...]` | Session speed, failures by cause, byte volume, and quality summary (reads v1, v2, v3, and v4 logs). |
| `dtv8 doctor [--home DIR] [--json] [project]` | Check installs, logins, remembered pauses, config warnings, and project rules. |

### New CLI flags (all optional; defaults preserve v1/v2/v3 parity)

| Flag | Default | What it does |
|---|---|---|
| `--pretest CMD` / `--repro CMD` | off | Run `CMD` before Round 1 and pin its output (`auto` reuses `--test`). |
| `--fact-check` | off | Run a dedicated read-only fact-check on key & uncited claims before consensus. |
| `--effort small\|medium\|full\|auto` | `full` | Scale member count and rounds to task size. |
| `--preflight-strict` | off | Exit `2` before Round 1 if a required leader, builder, or reviewer is unavailable. |
| `--quality-weights` | off | Show claim-grade track record to the leader/consensus writer, weight `sdk.vote` by claim grades (local members capped below the leader), and prefer higher-accuracy reviewers. |
| `--notify` | off | Send a phone alert when done (and an urgent alert if human attention is needed). |
| `--upgrade-models` | off | Sync compatible model upgrades, free additions, and retired-model replacements before starting. |

## Settings, isolation, and compatibility

**Build turns are sandboxed (needs `bubblewrap`: `apt install bubblewrap`).** A member that may change files runs inside
`bwrap` with every key folder (`~/.ssh`, `~/.gnupg`, `~/.config/sharedlib`, `~/.config/dtv*`, ...) replaced by an empty
folder, so neither its file tools nor its shell commands can read your keys. A CLI's own permission rules are not enough:
in a test, agy's deny rules blocked its file tool but `cat` in its shell still read the file. Turn off per member with
`"isolate_builds": false`, or for a run with `DTV8_NO_ISOLATION=1`. Without bwrap installed, dtv8 warns once and runs as before.

- Settings, transcripts, checkpoints, progress, usage memory, and quality history live in `~/.config/dtv8/` (overridable via `--home DIR` or `$DTV8_HOME`).
- First run seeds `config.json` read-only from `~/.config/dtv3/config.json` (else `dtv2`, else `debating`) without modifying any existing tool.
- `keys.env` is read into memory only (from `dtv8` → `dtv3` → `dtv2` → `debating`) and never copied or printed.
- **All Bots Control Center (`sharedlib/hub.py`):** `dtv8` writes standard `sharedlib.progress`-compatible JSON to `~/.config/dtv8/progress.json` (`status_line` field) while keeping `sessions/YYYYMMDD-HHMMSS.md` 100% unchanged (zero new heading kinds; sidecars never end in `.md`).
- **Python SDK & `--json`:** Other bots can call `dtv8.py ... --json` or import `from dtv8.sdk import debate, vote, cross_check, run_debate` (now supporting `pretest`, `fact_check`, `effort`, `preflight_strict`, `quality_weights`, and `notify`).

### Local compactor (b5, default off)

| Key in `config.json` | Default | Meaning |
|---|---|---|
| `compact` | `false` | When `true`, each member turn is summarized by a local model after it is written. A summary is used only if it is ready when that round freezes (round r freezes at the start of round r+2). Otherwise the round freezes as full text, and a summary that arrives later is discarded. The transcript and `.md` log are never edited. |
| `compactor_model` | `qwen3.5:9b` | Runs only if this model is already the only loaded Ollama model. Busy lock, nothing loaded, or another model loaded (e.g. gemma) means skip: it never loads or swaps a model. |

A restore guard puts back, word for word, every sentence whose file:line cite, number, `[unverified]`/`[hypothesis]` tag or negation the summary dropped. A result of 90% or more of the original size is replaced by the full text. Limitation: a rephrased negation flip with the same number of negations is not caught. A compaction that has started holds the machine-wide Ollama lock for up to 180 s. Calls and skips are logged in `quality.jsonl` as member `compactor`.

## Checking that it works

```bash
cd ~/dtv8
python3 -m compileall -q dtv8 dtv8.py tests
python3 -m unittest discover -s tests -v
python3 dtv8.py bench --mode dry --engines v1,dtv8        # harness check only; numbers are simulated
python3 dtv8.py bench --mode live --engines dtv4,dtv8 --repeat 3   # real comparison (costs Claude usage)
```

**dtv8 changes so far (5.0.0-dev, see decisions.md D-501..D-504):** config/keys seed from `~/.config/dtv4` first;
`RELEASED` is written only by `evolve.write_released()` after tests + strict review PASS + `dtv8 bench --mode dry`
exiting 0 with every task verifier run (b8: a smoke check only; dry numbers are simulated and never compared; a live
bench is optional and informational, never required - the owner 2026-12-26 "skip benchmark"); fix loops follow a typed
plan filled from the consensus: a step that fails twice, or >=70% of a set call budget, makes the leader re-plan ONCE
(budget = config `call_budget`, default 0 = off; needs `--max-fix-loops`),
and the next trigger stops the fix loops (`replans` / `replan_stopped` in the outcomes; never raises the caps); `bench` knows dtv4 and gives paired engines identical flags (`--repeat N`); the build verifier is from a
different vendor than the builder when one is available; per-member seconds per turn are recorded and shown in
`dtv8 quality`. No live bench has been run on 5.0.0-dev yet, so there are no measured gains to report.

All tests use fake members and temporary folders — zero AI calls, zero network calls, and zero writes to real `~/.config/`.
