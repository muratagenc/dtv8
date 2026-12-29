# dtv8 — lab notebook (decisions, evidence, verification)

Built 2026-12-16 in `~/swhouse/projects/dtv8` from a clean copy of `dtv3` (leaving live v1 `debating`, `dtv2`, `dtv3`, and the running `tradebot4` session 100% untouched).

## Root-cause evidence from live `dtv3` run (`20261216-230829.md`)

During tonight's `tradebot4` run, `opus` failed in `0.0s` repeatedly at every phase with:
```
exit 1: All Claude accounts are out of usage (1-main, 2-backup, 3-murat); first back: 3-murat · resets 1:12am (Dec 17) · last message: Claude Code session hit its limit · resets 1:10am
```
Why `dtv3` kept retrying it:
1. `dtv3/limits.py` `LIMIT_FAIL_RE` matched `hit your ... limit` and `usage limit`, NOT `out of usage`, `hit its limit`, or `ClaudeLimitError`. So `is_limit_error()` returned `False` and `Room.pause_account()` never ran!
2. `dtv3/limits.py` `AMPM_RE` only matched a date *before* the clock time (`Dec 17 1:12am`), NOT `claude_cli`'s trailing date format `resets 1:12am (Dec 17)`.
3. Pauses lived only in memory per `Room`, so a new run forgot them and never checked `claude_cli`'s account pool before starting.

## Decisions (D4-01 .. D4-09)

### D4-01 Foundation & isolation (`__init__.py`, `config.py`)
- Bumped `__version__` to `"4.0.0"`.
- Added `V3_HOME_DEFAULT` (`~/.config/dtv3`, overridable via `DTV8_V3_HOME`) so `dtv8` seeds read-only from `dtv3` → `dtv2` → `v1`.
- Added `~/.config/dtv3` to `SECRET_DIRS` alongside `~/.config/dtv8`, `~/.config/dtv2`, `~/.config/debating`, `~/.config/sharedlib`, `~/.ssh`, `~/.gnupg` (fixing the sed gap from the initial copy).

### D4-02 Persistent usage-limit memory & `claude_cli` limit parsing (Improvement #1 — `limits.py`, `usage.py`, `room.py`)
- Updated `LIMIT_FAIL_RE`, `LIMIT_REPLY_RE`, and `LIMIT_WORDS` to catch `out of usage`, `hit (your|its|the) ... limit`, and `ClaudeLimitError`.
- Added `_after_date()` in `limits.py` so `resets 1:12am (Dec 17)` and multi-day `resets 5:02am (Dec 18)` parse the exact date.
- Added `dtv8/usage.py` (`UsageMemory` writing `~/.config/dtv8/accounts_out.json` with mode `0600` + guarded read-only `probe_claude_cli_limit()`).
- `Room` loads active cooldowns at startup, persists every limit hit, clears them when expired or after a `--wait-on-limit` sleep, and checks `self.available(rev)` inside `verify()` so paused reviewers are skipped immediately.
- Added `dtv8 usage [show|clear [account]]` and interactive `/usage`.

### D4-03 Preflight readiness check before Round 1 (Improvement #2 — `preflight.py`, `api.py`, `cli.py`)
- `check_preflight(room, opts)` checks ready vs. paused members, leader, hands-on builder (for `--build`), independent reviewers (for `--verify`/`--verify-strict`), and earliest reset timestamp.
- Always logs clear warnings; waits once up front when `--wait-on-limit` is set and a known reset will restore a required account; stops cleanly with exit `2` before burning Round 1 credits when `--preflight-strict` is enabled (or nobody is ready).

### D4-04 Quality & accuracy tracking across sessions (Improvement #3 — `quality.py`, `room.py`, `metrics.py`)
- Appends structured session outcomes (first-try build pass, fix loops, per-member citation ratio, verified/refuted claims) and manual claim grades (`dtv8 quality grade`) to `~/.config/dtv8/quality.jsonl` under `flock`.
- Computes smoothed Beta-prior composite reliability per member (`member_scores()`).
- Opt-in `--quality-weights` injects a factual track-record table into the leader's prompt and orders `verify()` reviewers by descending reliability.
- `dtv8 metrics --json` includes the aggregate `"quality"` summary when `quality.jsonl` exists.

### D4-05 Evidence discipline & pre-consensus fact-checking (Improvement #4 — `evidence.py`, `room.py`, `api.py`)
- Added `EVIDENCE_RULE` to prompt standards requiring `path/file:line` or command/output proof (or explicit `[hypothesis]`/`[unverified]` labels) for every number, count, or file claim.
- `audit_evidence()` deterministically flags uncited numeric/metric claims outside fenced code blocks.
- Opt-in `--fact-check` (and interactive `/factcheck`) runs a read-only checker turn (preferring a `FACT`/`CHECKER` member like `haiku`) before consensus, logged with existing `[msg]` heading so v1/v2/v3 `metrics` and `hub.py` parsers stay 100% compatible. Parses `VERIFIED:`/`REFUTED:`/`UNCHECKED:` lines and feeds per-member accuracy into `quality.jsonl`.

### D4-06 Pre-debate reproduction/test run (Improvement #5 — `room.py`, `api.py`, `cli.py`)
- Added `--pretest CMD` (alias `--repro CMD`; `auto` reuses `--test`) and interactive `/pretest CMD`.
- Runs `CMD` via `proc.run_group` before Round 1 and pins the output (`kind="test"`, `pin=True`, `round_no=0`) so every Round 1 and follow-up member sees the real failure instead of guessing. Resumable via `_step(room, "pretest")`.

### D4-07 Task-matched effort tiers (Improvement #6 — `effort.py`, `api.py`, `cli.py`)
- Added `--effort small|medium|full|auto` (default `full` for drop-in parity) and interactive `/effort`.
- `small` trims to 2–3 members and 1 round; `medium` trims to 4–5 members and 2 rounds; `auto` classifies the brief deterministically by scope keywords and length. Always keeps the leader (and builder if `--build`) plus at least one non-Claude critic when available.

### D4-08 Live progress reporting & phone alerts (Improvement #7 — `progress.py`, `room.py`, `api.py`, `cli.py`)
- `DebateProgress` atomically writes `~/.config/dtv8/progress.json` and `~/.config/dtv8/runs/<stamp>.progress.json` in `sharedlib.progress`-compatible JSON with `status_line` (`"<project>: round 2 of 2, gemini speaking, 23 min"`).
- Added `dtv8 status [--json]` to inspect live or latest progress.
- Opt-in `--notify` sends completion phone alerts via guarded `sharedlib.notify.Notifier` and urgent human-needed alerts via guarded `sharedlib.alert.needed` on failures/preflight blocks (never triggers in tests; injectable hooks verified in unit tests).
- Left `sharedlib/hub.py` untouched (external library safety); `hub.py`'s `/panel/debate` can optionally display `read_progress(H / ".config/dtv8")["status_line"]` in 3 lines whenever desired.

### D4-09 Reproducible engine benchmark harness (Improvement #8 — `bench.py`, `cli.py`)
- Added `dtv8 bench [--mode dry|live] [--engines v1,dtv8] [--tasks ...] [--json]` with 3 isolated ground-truth tasks (`off_by_one_bug`, `false_claim_audit`, `corrupt_config_fix`) comparing correctness, wall time, turns, failures, and normalized credit estimates.
- `dry` mode runs offline with zero AI/network calls for CI; `live` mode invokes real `debating` / `dtv3` / `dtv8` binaries in fresh temporary directories.

### D4-10 Automatic compatible model lifecycle (`models.py`, `cli.py`)
- Discovers models across `agy models`, OpenAI-compatible `GET /models`, and local Ollama `GET /api/tags` (Claude floating aliases `opus`/`sonnet`/`haiku`/`fable` are recognized as auto-latest).
- Performs three safe lifecycle actions with automatic `config.json.bak-models-*` backup, optional canary verification, audit log (`model_upgrades.jsonl`), and instant `dtv8 models rollback`:
  1. **Upgrade:** strictly newer version in the exact same family and effort tier (respecting HW local-model size cap for Ollama; rejects non-chat/embedding/audio/deprecated models).
  2. **Add new free models:** adds newly available `$0` models (`agy`, local Ollama within HW cap, `:free` API routes) from uncovered families, capped at `max_auto_free_members` (default 2) per sync.
  3. **Replace or disable retired models:** only when a provider returns a live non-empty catalog (never on offline/timeout!), replaces missing models with the closest compatible available model, or disables (or `--prune` removes) them safely while protecting `leader`/`leader_backups`.

### D4-11 Hardware profiler & weekly HW/SW self-evolution engine (`hardware.py`, `evolve.py`, `cli.py`)
- `hardware.py` profiles CPU cores/ISA (`avx2`/`avx512f`/`amx_tile`/`neon`/`sve`), RAM, NVIDIA/AMD/Intel GPUs + VRAM, NPUs (`/dev/accel`, PCI), TPUs (Coral/Cloud PCI, `/dev/apex_*`), and installed ML frameworks (`torch`, `jax`, `onnxruntime`, `openvino`, `llama_cpp`, `vllm`, `ollama`), classifying into a hardware tier with concrete tuning (`ollama_num_ctx`, `max_local_model_b`, foreground vs background local critic, accelerator architecture ideas).
- `evolve.py` runs weekly (default 7 days) OR immediately when hardware upgrades are detected (`evolution_state.json`), auditing hardware diff, model roster changes, AST codebase complexity hotspots, and quality metrics, then creating the next unused sibling `dtv<N+1>` folder (`prev_ref/`, `hw_profile.json`, `.debating.md`, `brief-dtv<N+1>.md`) and invoking the team to engineer, build, strictly verify, and test the new version without touching running versions.
- `dtv8 evolve schedule install|remove|status` manages a single tagged weekly cron entry (`# dtv8-weekly-evolve`, Sunday 03:00, outside trading hours) without disturbing existing cron jobs.


## D-501 (2026-12-17, opus, round 1) — dtv8 blockers before any feature
- Seed config/keys from `~/.config/dtv4` first (`config.v4_home`, `DTV8_V4_HOME`); dtv4 added to `SECRET_DIRS`. Older homes stay as fallbacks.
- RELEASED gate: `evolve.can_release()` = tests pass AND strict review PASS AND live bench non-inferior
  (>=3 runs each, pass_rate >=, wall_s <= 1.1x, credits_est <=; dry bench never counts). `write_released()` is the only writer.
- `run_evolution` records `built_version` on exit 0; `latest_version` only if the child wrote RELEASED and its tests pass on
  evolve's own re-run (else RELEASED -> RELEASED.revoked). Child `.debating.md` now carries the RELEASED rule.
- Rule 2 (sharedlib?): no — the gate is dtv-specific; revisit if other projects need a release gate.
- Tests: tests/test_release_gate.py (9). Suite 225 OK.

## D-502 (2026-12-17, opus, round 2) — fair dtv4-vs-dtv8 bench
- `bench.ENGINE_CAPS` lists the flags each engine accepts (dtv4/dtv8: home, effort, pretest — checked with
  `dtv4.py --help`; dtv2/dtv3: home; v1: none). A comparison uses only the flags ALL engines share (`common_caps`),
  so `--engines dtv4,dtv8` runs both with `--effort auto --pretest`, and `dtv3,dtv8` runs neither.
- `check_engine()` fails fast (exit 2, "engine 'dtv4' not found at ...") before any credits are spent.
- `--repeat N` (engines interleaved per task); `gate_summary()` returns the per-run-mean dict `evolve.bench_not_worse()`
  reads. Dry output now carries a "NOT evidence" banner (dry turns/credits are hardcoded).
- Cross-vendor verifier: `room.verify()` orders reviewers by (CLI first, other vendor than the builder first,
  reliability, list order). `runner.vendor_family()` folds claude-* accounts into "claude". CLI stays the first key on
  purpose: a reviewer that can read the files beats a cross-vendor one that cannot. Same vendor only as fallback.
- Rule 2 (sharedlib?): no — engine flag maps and the member/vendor model are dtv-specific.

## D-503 (2026-12-17, opus, round 2) — per-member latency, measurement only
- `room.member_secs` collects seconds per member turn (side dict; transcript/sidecar format unchanged for dtv4 parity).
  `quality.record_session_outcome(latency=...)` stores it as `latency` in quality.jsonl (key omitted when empty).
- `quality.latency_medians(home, effort=, window=20)` = rolling median per member; shown in `dtv8 quality`.
- No routing change. Latency-aware small-effort routing waits for real data (round-1 plan item 7).
- Rule 2 (sharedlib?): the rolling median is generic, but a 5-line median does not justify a sharedlib change
  (house rule: separate tested change only if truly shared). Revisit if a second project needs it.

## D-504 (2026-12-17, opus, round 2) — version strings
- `__version__` stays `5.0.0-dev`; module docstring, CLI description and README title now say version 5.
  BENCHMARK_REPORT.md keeps its `4.0.0` label (that is what was measured) with a note that it predates 5.0.0-dev.
- Tests: tests/test_v5_upgrades.py (13; mutation-checked: removing the vendor key or the shared-caps
  intersection makes 2 of them fail). Suite 238 OK (1 skipped).

## Patch 2026-12-17 night: limit loop (the owner: "fix pls")
Problem: with wait_on_limit, an account whose limit "resets" but comes straight back (wrong reset time: Google 22:43-23:09,
claude-fable 07:00-11:30) made the whole team wait forever (room.call retried with no cap).
Fix: Room.limit_strikes counts limit hits in a row per account (reset on any good reply). Above `limit_max_waits`
(default 3; 0 = old behaviour) the account is benched for the run with a plain log line, unless it holds the only
members that can still build (then it keeps waiting). Tests: tests/test_limit_loop_patch.py (4). Backups *.bak-20261217-limitloop.
Shared library? No: tied to the debate room's member/account model.

## 2026-12-24 — Claude back in the team; unreachable = dropped; local only = NO TEAM (the owner)
- the owner had moved dtv8 to Grok CLI + local Qwen (12-21) to test; asked to put Claude back ("you can add multiple claude
  models"): opus (senior reviewer), sonnet (critic), haiku (fast checker) enabled; grok stays leader; backups opus, sonnet, qwen.
- the owner: "if a model is not reachable, it should be disabled. if there is no model available except the local model,
  there is no team, therefore everything stops." -> Room.check_team / NoTeam; limits never wait (wait_on_limit no
  longer waits); preflight never waits; member failing 2 turns in a row dropped for the run; exit 3 + "NO TEAM".
- Callers: sharedlib.team.NO_TEAM_EXIT / is_no_team / NoTeam; Jessica says "no team" (no local answer); tradebot4
  team_ai stops on no_team, never answers with the local model alone; claude_cli free-voice fallback without "local".

## 2026-12-24 23:00 Gemini is a full team member (the owner)
the owner: "how about gemini i also have gemini pro" / "we need to test/add gemini to the debate team" / "gemini should be
a natural team member, not an outsider". gemini (agy, gemini-4-neon-high, a Google account) enabled with a
normal TEAM MEMBER role (propose, review with file:line, build when asked), added to leader_backups
(opus, sonnet, gemini, qwen), roster grok-claude-gemini-qwen. Same in ~/.config/dtv8/config.json (backup
config.json.bak-20261224-gemini) and dtv8/config.py (backup .bak-20261224-gemini). Live: `agy -p` answered in 34 s on
the slow Starlink backup. Tests: test_grok_roster updated; suite OK.
- 23:15 live test (gemini + qwen only, Claude off, Grok out): gemini FAILED - model `gemini-4-neon-high` no longer exists
  in agy (now Gemini Helium / Hydrogen) -> switched to `gemini-helium-high` (tested OK). Found a hole in the no-team
  rule: after gemini failed once (not yet dropped), local qwen became acting leader and answered alone, inventing
  files. Fix (room.py, backup .bak-20261224-gemini): leader() never picks a local model; check_round_answered() raises
  NoTeam when no outside member answered in a round. 2 new tests in test_limit_loop_patch.py; suite OK.

## 2026-12-26 agy automatic re-sign-in (bug fix, Claude Code for the owner)
agy members were dropped as 'not signed in' whenever `agy usage` failed (also on quota). agy signs itself in when it starts, so the check now lets agy run one tiny turn and checks again; only then are the members dropped. Dissent: none (owner request).

## 2026-12-26 dtv8: required members (owner rule, the owner)
Grok, Claude and Gemini, each with all their submodels, must be online for any debate to take place. dtv8 = dtv5 +
`required_members` in config (opus, sonnet, haiku, fable, gemini, gemini-hydrogen, gemini-carbon, grok, grok-4.6;
fable/hydrogen/carbon re-enabled, grok-4.6 added), preflight blocks with exit 2 before any AI call when one is not
online (paused, not ready, or missing), and `dtv8 gate` (exit 0 / 4) for queues. Own config ~/.config/dtv8 (seeded
from dtv5). dtv5 stays for rollback. Tests 252 OK. Dissent: none (owner rule).

## 2026-12-26 02:40 - only Grok is mandatory; compact reset times
- the owner 02:36: "update the debate team, only grok is mandatory". ~/.config/dtv8/config.json required_members =
  [grok, grok-4.6] (Grok and its submodel, per the 12-26 "submodels too" rule). Claude and Gemini members still join
  when online; a debate no longer waits for them. Backup config.json.bak-20261226-grokonly.
- Bug fix: agy's "Resets in 140h20m6s" was parsed as 6 s (the `\b` after each unit needs a break between parts).
  Gemini's Google quota is out for ~140 h (until about 12-31 23:00), so it was retried every 30 min.

## 2026-12-26 dtv8-design consensus (leader grok; DESIGN ONLY, no code)

Full text: `debate/dtv8-design-consensus.md`.

- Framework: **own orchestrator**. Resume already fsyncs after every log (`room.py:336-338`, `state.py:92-113`);
  LangGraph 1.3.6 (MIT, wheel 280583 B, needs langchain-core) and Agent Framework 1.29.0 would rewrite the
  drop-in `Room` loop. `.debating.md` forbids pip installs. GEPA deferred (prompt optimizer, not orchestrator).
- Memory: SQLite FTS5 in `~/.config/dtv8/memory/` (FTS5 OK, sqlite 3.45.1). No Mem0/Letta/Graphiti
  (Letta linux wheel 79399718 B; Graphiti needs neo4j+openai). Promote to `verified` only after an external check.
- Hallucination: keep blind → fact-check → consensus → verify. Add deterministic REFUTED mask. Skip full EviMAD.
- Plan: typed sidecar beside `last_plan` text; re-plan on stall≥2 or 70% call budget.
- Bench: local 3-task live bench stays the build gate. Public: 30 SimpleQA Verified (HF gated=False), 30
  LongMemEval oracle, 30 NATURAL PLAN trip. Skip Terminal-Bench/SWE-bench (no Docker). Paired, 3 repeats,
  −10 point non-inferiority margin. Official GPT judges forbidden; local scorers only.
- Tests this step: `Ran 254 tests in 18.201s` / `OK (skipped=1)`. dtv8 has no `.git`; b0 must tarball.
- Questions for the owner: (1) local bench as build skill until Docker exists? (2) CLI call cap for the public harness.
- Rule 2: memory store is generic; implement in dtv8 first, propose `sharedlib.factmem` after b3.
- Dissent recorded: haiku wanted checkpoint-first and framework-after-baseline; rejected because resume already ships.

## 2026-12-26 dtv8-design consensus round 2 (leader grok; DESIGN ONLY, no code)

Full text: `debate/dtv8-design-consensus.md` (revised).

- Framework stays **own orchestrator**. Resume still fsyncs after every log (`dtv8/room.py:336-338`).
- Round-1 REFUTED **mask rejected**. `REFUTED:` lines are free text (`dtv8/evidence.py:130`); `format_factcheck_summary` already caps 8+6 (`dtv8/evidence.py:157-174`) and is injected only at consensus (`dtv8/room.py:1036-1045`). b4 pins a capped findings block and never deletes transcript lines. Unresolved REFUTED is labelled DISPUTED.
- `_CITE_RE` (`dtv8/evidence.py:34-43`) is a detector, not a resolver: this turn it matched `dtv8/room.py:99999` and `no/such/file.py:1`. Promote `verified`/`refuted` only when the citation resolves mechanically. File:line facts expire on digest change.
- `last_factcheck` / `last_test_output` / `last_reviewer` are omitted from `snapshot` (`dtv8/room.py:341-358`) and `restore_room` (`dtv8/api.py:454-469`). b1 persists them with the Plan.
- 120 kB `_cap_utf8` applies only when the command has `{prompt}` (`dtv8/runner.py:261-263`). Claude stdin and grok `--prompt-file` bypass it. b3 adds `prompt_bytes`.
- SimpleQA Verified HF API this turn: `"gated":false`. Card requires no tools. Live Claude/Grok still have `WebSearch,WebFetch` (`dtv8/config.py:57,89`). b6 uses a harness-only tools-off overlay, isolated memory per item, and a planted false `file:line` fixture. SimpleQA stays because the Lead named it; it is labelled parametric closed-book factuality.
- MAD-M² verified: Tian et al., *Multi-Agent Debate with Memory Masking*, arXiv:2603.20215, submitted 2026-03-03, ICLR 2026. dtv8 does not implement that masker.
- Bench simulation this turn (2000 trials, cluster bootstrap over items): at n=30 equal acc 0.70, P(bootstrap lower 95% > −10) = 0.3205; P(mean ≥ −10) = 0.942; if dtv8 is 10 pts worse, P(mean ≥ −10) = 0.5015. Public skills are a −10 mean screen with reported CIs. Hard RELEASED gate stays local live bench (`dtv8/evolve.py:62-78`).
- Tests this turn: `Ran 254 tests in 17.828s` / `OK (skipped=1)`. RAM `MemAvailable: 6292904 kB`. Disk `18G` free. sqlite 3.45.1, FTS5 OK.
- Questions for the owner unchanged: (1) local bench as build skill until Docker exists? (2) CLI call cap for the public harness.
- Dissent recorded: grok-4.6 wanted SimpleQA dropped as the team-hallucination skill and a CI-only public gate; rejected as above. Qwen’s 2024/O(n)/2 GB claims rejected on the fetched abstract, FTS5, and `/proc/meminfo`.

## 2026-12-26 dtv8-design2 consensus (leader grok; DESIGN ONLY, no code)

Full text: `debate/dtv8-design2-consensus.md`. Owner 23:24: skip public benches; dry local bench stays only if it costs no extra AI calls.

- Dry bench: **YES**, zero AI calls. `grep` on `dtv8/bench.py` found `subprocess` only in `_live_runner` (`bench.py:287`). `python3 dtv8.py bench --mode dry --json` returned `"mode": "dry"`, dtv8 `wall_s: 0.002`, hardcoded turns. Dry is a RELEASED **smoke** check, not a quality compare (`bench.py:407-408`). Live bench is out of the automatic gate. Today’s `evolve.py:63-68` still requires live; b8 changes that.
- Token accounting first (new b2): Claude `--output-format json` four usage fields kept separate; others bytes + `est_tokens=chars/4` `[hypothesis]`. `config.py:74-75` has no `--output-format` today. Lead’s 5,490+4,073=9,563 baseline remains `[unverified]` this turn (no live `claude -p`).
- Prompt cache (1d, in b3): shared prefix first; per-member `system_prompt` (`room.py:445`) and growing checkpoints (`room.py:533`) currently break a stable prefix.
- Compactor (b5): config `compactor_model` (default qwen3.5:9b until other local results land); last round always full; restore dropped cites/numbers/labels/negations as whole sentences; late or failed summary → full text; one Ollama lock, member turn wins.
- Early stop / escalate / gemma (b7, skip/stop default off until b2 logs): never stop in round 1; dissenter and planted-error block stop; escalate on deterministic triggers, not self-reported confidence; gemma standby only, never leads, delimiter `<<<DTV8_REPLY>>>` strips leaks.
- Papers fetched: S²-MAD arXiv:2502.04790; DySCo arXiv:2606.01828; LASE arXiv:2610.16343. Ideas only, not those algorithms.
- Renumbered: b0 snapshot, b1 Plan, b2 tokens, b3 memory+prefix, b4 findings, b5 compact, b6 weights, b7 adapt/escalate/gemma, b8 re-plan + new gate. Public b6/b8 removed.
- Questions for the owner: none.
- Dissent recorded: haiku wanted agreeing members to restate a checked claim (rejected: extra calls); opus wanted dry “not worse than dtv6” (rejected: dry scores are hardcoded).

## 2026-12-26 dtv8-design2 consensus round 2 (leader grok; DESIGN ONLY, no code)

Full text: `debate/dtv8-design2-consensus.md` (revised).

- Dry bench still **YES**. This turn: `python3 dtv8.py bench --mode dry --json` → `"mode": "dry"`, dtv8 `passed: 3`, `wall_s: 0.001`. `subprocess.run` only in `_live_runner` (`bench.py:287`). Gate today still rejects dry (`evolve.py:63-68`, `tests/test_release_gate.py:50`).
- Tests this turn: `Ran 254 tests in 18.227s` / `OK (skipped=1)`. `tests/` already exists. Haiku’s “create tests/” rejected.
- JSON limit hole **reproduced**: fake stdout `{"is_error":false,"result":"You've hit your limit …"}` → `_failure_text` empty, `check_reply` PASSED. Same text after peel → `check_reply` raised. b2 must peel JSON, run `check_reply` on `result`, log `kind=call` (not session rows: `quality.py:158-160`).
- 1d: frozen append-only summary chunks; checkpoints/git/roster currently bust the prefix (`room.py:448`, `:533`, `render.py:55-57`). No cache saving claimed until b2 `--tools ""` probe.
- Compactor default off until measured; queued not parallel; skip compact if seated local model ≠ `compactor_model`. Restore dropped cites **and** numbers as whole sentences.
- Gemma: add disabled seat to default `config.py` TEAM (live already has it, `config.json:349-360`). Never leads; NO TEAM unchanged. Delimiter strip; no marker → leave think-stripped text.
- Skip/stop default off; findings-block stop, not prose agreement; skip ≠ drop (`required_members` stay online).
- Papers re-fetched: S²-MAD skips on identical extracted answers or embeddings; LASE gates on `LP_min`. Ideas only.
- Questions for the owner: none.
- Dissent recorded: deepseek wanted lazy-only batched compact and a live JSON probe this step; rejected (brief says compact after each write; live probe moves to b2). Haiku wanted a Lead question on 60k vs 40k; rejected (`config.json:6-7` is already 60000/40000).

## 2026-12-26 dtv8-design2 consensus debate round 2 (leader grok; DESIGN ONLY, no code)

Full text: `debate/dtv8-design2-consensus.md` (revised).

- Tests this turn: `python3 -m unittest discover -s tests -q` from `~/swhouse/projects/dtv8` → `Ran 254 tests in 19.203s` / `OK (skipped=1)`. Parent has 30 `test_*.py`. Inner `dtv8/` is the package only.
- Dry bench this turn: `"mode": "dry"`, dtv8 `passed: 3`, `wall_s: 0.001`. Still smoke only.
- JSON peel must sit in `_run_cli_once` after `runner.py:297` and before `:300`, because `Runner.__call__` already runs `check_reply` at `:417`. This turn: raw envelope length 216 → `check_reply` PASSED; peeled `result` raised; padded envelope length 613 also PASSED. Empty `result:""` envelope is truthy (length 51). Tests 7–10 added (empty result, `output_bytes`, truncated JSON, non-string `result`).
- Renderer demo: over-budget limit 800, 8 then 9 fake entries, common prefix only 249 B. Under 60000, render(N) is a byte prefix of render(N+1). Frozen chunks bypass `render_transcript`, stored on disk with hash, never regenerated on resume.
- Cache TTL: `~/.config/dtv8/quality.jsonl` absent. This debate’s 22 Claude JSONL sessions: 18 with `ephemeral_1h_input_tokens > 0`, 0 with 5 m writes, 17 with cache_read > 0. Haiku `.../c9a455d1-075e-4081-9cb1-721767030517.jsonl:29` has `"promptCacheRequested":"1h"`. Median same-model session-start gap 815.6 s; 18/18 gaps ≤ 3600 s. 5-minute TTL claim contradicted. No saving claimed until b2.
- Ollama lock is `sharedlib.ollama.turn` (`ollama.py:91-111`), not `proc.py` (grep: no matches). Compact uses `wait_s=0` and skips on busy. Default `chat_message` `wait_s=1800`.
- No per-turn findings block: case-insensitive `finding` in `room.py` hits only `:1037`. 1b waits on b4. Log `kind=skip`.
- House rules re-read every prompt (`room.py:488`, `:557`); prefix may change only when `.debating.md` bytes change.
- Questions for the owner: none.
- Dissent recorded: deepseek wanted a new dtv8 Ollama lock and dropping `system=`; rejected (lock already in sharedlib; CLI ignores `system=`). Haiku wanted a live JSON probe this step; rejected (design-only; envelope keys stay b2).

## 2026-12-27 dtv8-b1: typed Plan + snapshot hole (acting leader opus; grok's turn failed, its tests kept)

- D-b1-1 `dtv8/plan.py`: `Plan`/`PlanStep` per design 1 §4, sitting BESIDE `Room.last_plan`. `last_plan` stays the consensus
  text (api.py:104, cli.py:579, room.py:1075/1083/1232 unchanged). DeepSeek's "replace last_plan" is rejected (design 1 §4,
  drop-in risk). `Plan.from_dict` returns None for non-dicts and drops malformed steps. b1 never fills `room.plan` (b7/b8 will).
- D-b1-2 Still `SCHEMA = 1`. The new sidecar keys are optional: `plan` (always `to_dict()`, because save uses default=str),
  `last_factcheck`, `last_test_output` (capped at the last 6000 chars), `last_reviewer`. Wrong-typed values restore as None.
- D-b1-3 Fallback for old sidecars: if `last_factcheck` is missing and "factcheck" is in steps_done, re-parse the newest
  pinned non-human `msg` entry that has VERIFIED/REFUTED/UNCHECKED lines (api.py `_reparse_factcheck`).
- D-b1-4 `/clear` also resets `plan` and `last_factcheck` (stale findings would otherwise feed the next consensus).
  It does not reset `last_test_output`, which is real test output for the current project files.
- Rule 2: not sharedlib. Plan is specific to dtv8's rounds, fix loops and budget. A generic "step plan + stall counter" may move there later.
- D-b1-5 (review follow-up) The D-b1-3 fallback could pick the wrong entry: debate turns are pinned `msg` too (room.py:1000),
  so a later round quoting `VERIFIED:` beat the real fact-check. Test
  `test_old_sidecar_reparse_skips_later_round_quoting_verified` failed before the fix ('lead' != 'm1'). Fix: skip entries whose
  `round` is greater than the last `round:k` recorded before "factcheck" in steps_done. Remaining gap: if the fact-check turn
  failed, a debate msg from the same round that quotes those markers can still be picked. This only affects old sidecars.
- D-b1-6 (Disputed #3) `/clear` keeps `last_test_output` and `last_reviewer` (as D-b1-4 says). The fix loop uses fresh
  `out["test_out"]` first (api.py:252). The Lead can change this in b2 if wanted.

## 2026-12-27 dtv8-b2: per-call token accounting (design2 §1a) + extras (acting leader opus; grok's turn failed)

- D-b2-1 `--output-format json` is injected in `runner.build_command` for any `claude` debate_cmd/build_cmd that has no
  `--output-format` yet (never overrides e.g. `stream-json`). Reason: the live `~/.config/dtv8/config.json` stores its own
  Claude cmds and `load_config` only fills missing top-level keys, so a defaults-only change would never reach real runs.
  The config file on disk is not rewritten (dtv4 drop-in). Grok stays `--output-format plain`.
- D-b2-2 `runner.peel_cli_json` runs in `_run_cli_once` right after `out = stdout.strip()` and BEFORE the auto-denied/empty/
  exit checks, only when the cmd carries `--output-format json` (no JSON sniffing; non-Claude stdout untouched).
  Not JSON / truncated -> raw text, usage null. `result` missing/non-string -> RuntimeError "no text `result`" (not
  "empty reply"). `result:""` -> the existing empty-reply error. `is_error:true` -> `RuntimeError("exit 1: <result>")`
  with `err.output` = peeled text, so `is_limit_error` pauses the account like today. `check_reply` sees only `result`.
- D-b2-3 `claude_cli.run_command` returns the raw `subprocess.run` result (`claude_cli/__init__.py:592,614`), so the
  envelope reaches dtv8 unpeeled (DeepSeek's concern checked read-only).
- D-b2-4 Usage channel: a thread-local in runner (`take_usage()`), cleared at the start of every CLI call. Room members
  run in parallel threads on ONE Runner, so a shared `last_usage` would mix members up. `FakeCaller` stays `-> str`.
  `Room._call_once` (finally) writes one `kind=call` line per call (ok or failed): Claude -> `usage` (4 ints + num_turns)
  or null; others -> `est_tokens = (prompt+output bytes)//4`, `est_label "[hypothesis] bytes/4"`. Also `room.stats`
  and `progress.json` `tokens` totals (status_line unchanged). `quality.record_skip` writer added; skip logic is 1b/b7.
  [hypothesis] with `num_turns > 1` the usage sums all tool turns, so it is not "prompt size" (matters for b3).
- D-b2-5 Sessions dir 0700 and session files 0600 (chmod after create: umask/existing dirs); `open_existing` tightens old
  0644 files on resume. Sidecar was already 0600 (`state.py` save); now tested.
- D-b2-6 G79: "factcheck" is marked done only when `last_factcheck` is a parsed dict; a failed checker is re-run on resume.
  G83: `/clear` also resets `last_test_output`, `last_reviewer`, `last_builder` (overrides D-b1-4/D-b1-6 per the Lead).
- D-b2-7 The `_reparse_factcheck` pin and `_str_or_none` coercion were already in the tree (api.py:469-479, :500-501, test
  `test_old_sidecar_reparse_without_round_steps_skips_later_quote`); not redone.
- D-b2-8 A6 cite: live 60000/40000 = `~/.config/dtv8/config.json:7-8` (defaults `config.py:146-147`).
- D-b2-9 `tools/cache_probe.sh` written, NOT run (two identical `claude -p --output-format json --tools ""` calls).
- D-b2-10 (team synthesis plan item 2) The peel now also fires for `--output-format=json` (`runner._json_output`);
  before, injection was skipped for that form but the peel only matched the split form, so usage was silently null.
  Peel is gated on program `claude` too. Truncated envelope rule is PINNED by a test, pending Lead Q2: raw text is the
  reply, it passes `check_reply`, usage null (as the brief's "raw fallback"). Grok `plain` via the real Runner: stdout
  untouched even if it looks like JSON, `est_tokens` recorded, no `usage`.
- Rule 2: the peel is Claude Code output-format specific -> stays in dtv8. Proposal for claude_cli (not done here):
  `_failure_text` misses the `is_error:false` JSON envelope whose `result` is a limit message, so account switching does not
  fire on it; dtv8's `check_reply` after peel is the backstop.

## dtv8-b3 (2026-12-27, opus acting leader after grok's turn failed; grok's partial work = checkpoint #7, not used)
- D-b3-1 (A1) One prompt builder `Room.assemble` for debate/consensus/build/fact-check/verify: shared prefix
  (standards + evidence rule + house rules re-read every prompt + file list) -> frozen chunks -> identity/roster/
  quality summary/tool hint -> findings slot (team memory, fact-check summary) -> unfrozen tail
  ("=== DEBATE SO FAR ===") -> api/voice file contents -> checkpoints/git -> task. `system_prompt()` kept for callers.
- D-b3-2 (A2) Frozen-once: at the start of round k the contiguous transcript prefix holding rounds <= k-2 becomes
  `sessions/<stamp>.frozen/chunk-NNNN.txt` (tmp+fsync+link, never overwritten; an existing chunk is adopted only if
  byte-identical). Full text (no compactor yet). Sidecar key `frozen` = manifest {file, upto, bytes, sha256}; SCHEMA
  stays 1 (optional key). Resume reads the bytes from disk; missing/short/changed chunk -> StateError, no re-render.
- D-b3-3 (growth, Lead Q1) Per-member EPOCH: a member sees the newest chunks fitting `frozen_share` (default 0.6) of
  its transcript budget; the start only jumps forward (to half the cap) -> one cache miss per epoch, no rewrite.
  Pinned/human entries of chunks outside the epoch go back into the unfrozen tail (brief never lost).
- D-b3-4 (A8) File list (names + profile) frozen at set_project, sidecar key `frozen_files`, restored on resume.
  Query-ranked file CONTENTS (api/voice) moved to the unfrozen tail (`workspace.project_contents`).
- D-b3-5 (`prompt_bytes`) `{prompt}`-argv members have a 118,000-byte ceiling (or agent `max_prompt_bytes`); the
  assembler shrinks the tail first, then drops memory, then halves the frozen epoch, so `runner._cap_utf8`'s middle
  cut no longer fires on assembled prompts.
- D-b3-6 `system=` passed to callers is now the shared prefix: the prompt starts with it, so runner.py's existing
  `startswith(system)` strip for api/voice keeps working and identity appears once (deepseek's point 1). Test
  `test_v4_features` updated: the leader's quality summary is asserted in the prompt, not in `system`.
- D-b3-7 Memory `dtv8/memory.py`: `<home>/memory/<project-hash>.sqlite` (WAL, busy 10 s, 0600) + `memory.jsonl`.
  Mechanical resolver only: path:line inside the project (resolve() jail, symlinks followed, 1 <= line <= count) or a
  quoted snippet in pinned test output. URLs stay `open`. Expiry by per-file sha256 (a touch does not expire).
  FTS5 queries are built from bare words, each quoted (fuzz test). LIKE fallback without FTS5. Fed by `fact_check`
  only (fact_check default off -> empty memory until b4 feeds it); config `memory: false` disables it.
- Measured (fake members, 4 rounds, lead prompt before/after a new reply + roster change): budget 60000 -> common
  prefix 4,897 of 6,967 chars; budget 800 -> 1,825 of 4,340.
- Rule 2: the frozen-chunk store (write-once, hash manifest) and the FTS5 store + resolver are generic. Proposal for
  a separate tested sharedlib change: `sharedlib.frozen` and `sharedlib.memory`. Not done here (house rule).
- D-b3-8 (synthesis plan steps 4-5) `tests/test_prefix.py::LongRun`: 30 fake rounds, max_transcript_chars=6000,
  lead (claude) + m1 (`{prompt}` argv, 118,000-byte ceiling): 29 chunks frozen (round 30 freezes up to round 28); epoch start monotone; cache
  misses (previous shared+frozen head not a byte prefix of the next prompt) happen ONLY at epoch jumps: 5 misses
  in 30 rounds per member, final epoch start chunk 24; no prompt over its ceiling. `OutOfOrder`: a reply tagged
  round 0 appended after round 2-3 entries is frozen later inside a NEW chunk in transcript order; earlier chunk
  bytes unchanged (settles dispute 2 for the numbered-chunk design: chunks are index ranges, not rounds).
- Open review note (not changed, for the independent reviewer): `memory._SNIPPET` resolves a cite if any quoted
  snippet of >= 4 chars appears in pinned test output, so a cite quoting e.g. `"FAIL"` or `"test"` resolves
  trivially. Candidate fix: raise the minimum (e.g. 12 chars) or require the snippet to contain a non-word token.

## b4 - pinned findings block (2026-12-27, opus acting leader; grok's turn failed, its partial edits are checkpoint #11, not used)
- D-b4-1 One block, in the EXISTING A1 slot (`Room.assemble`: shared -> frozen -> identity -> memory -> FINDINGS ->
  tail). Rendered on every debate/build/verify/consensus prompt by `Room.findings_block()` ->
  `evidence.render_findings`. Consensus no longer adds its own `PRE-CONSENSUS FACT-CHECK FINDINGS` section (no
  duplicate). `assemble(findings=...)` stays as a test/extra overlay after the block.
- D-b4-2 Rows `{key, claim, cite, status OPEN|DISPUTED|VERIFIED|REFUTED, raised_by, round, checked_round, seq}` live in
  the session sidecar (`findings` optional key, schema stays 1), never in the .md. Status = the b3 resolver rule
  (`memory.check_status`, now shared with `record_check`): VERIFIED/REFUTED only when the cite resolves; unresolved
  REFUTED -> DISPUTED; else OPEN. Dedupe key = claim minus its trailing "(evidence)"; a re-check updates status in
  place and keeps the first raised_by/round (status rule refined in D-b4-8). `raised_by` = leading `[member]` tag if a
  real member, else the checker. `round` = the round of the CHECK that first recorded it (the raise round is not
  known mechanically - deepseek's point; not fabricated).
- D-b4-3 Cap: `findings_max_entries` 20, `findings_max_bytes` 4000 (DEFAULT_CONFIG only). Display: OPEN/DISPUTED
  oldest first, then closed oldest first. Over the cap, closed rows are dropped oldest first; unsettled rows only when
  they alone overflow (newest first) and a `+N more OPEN/DISPUTED ... not shown` line is always printed (haiku #1).
  Rejected: grok's four per-status caps (more keys, same effect).
- D-b4-4 A3: no block at all until a fact-check has run this session (`findings_round` None); a check with zero
  lines renders "No findings recorded by the last check." so absence != "no open findings".
- D-b4-5 Ceiling ladder: tail budget now subtracts the block; order tail -> memory -> findings (halve the byte cap,
  unsettled rows kept) -> frozen epoch. (Tested by D-b4-10.)
- D-b4-6 Injection: claims collapsed to one line, `==+` -> `=`, max 300 chars (test_findings `hostile`).
- D-b4-7 Resume restores rows from the sidecar (no SQLite re-ingest); a pre-b4 sidecar rebuilds rows from
  `last_factcheck` with the pure resolver. `/clear` empties the block.
- Not changed (scope): `memory._SNIPPET` 4-char minimum (b3 open review note) still lets a `"FAIL"` snippet
  resolve a REFUTED row; needs its own small change.
- Rule 2: the render/cap helper is generic-ish but its rows/statuses are dtv8's; stays in dtv8.
- D-b4-8 (follow-up, provisional pending Lead Q3) Status rule: a resolved status (VERIFIED/REFUTED) is replaced
  only by another resolved one; a later UNCHECKED or unresolved-cite re-check only bumps `checked_round`
  (`evidence.update_findings`). Before this, a weaker re-check downgraded a mechanical VERIFIED to OPEN.
  Tests: `test_findings.StatusRule`.
- D-b4-9 Dedupe key kept as "claim minus trailing (evidence)": the same claim with different evidence is one row,
  re-checked in place (needed for OPEN -> VERIFIED flips). Documented by `test_dedupe_key_ignores_trailing_evidence`.
- D-b4-10 Ceiling-ladder test `test_findings.ShrinkOrder.test_ladder_order` covers D-b4-5: scans ceilings and
  asserts memory goes before findings, findings reach their 500-byte floor before the frozen epoch is cut, and all
  four rungs are reached. Mutation check: swapping the memory/findings branches in `Room.assemble` makes it FAIL.
- Results 2026-12-27: `python3 -m unittest discover -s tests` -> Ran 334 tests, OK (skipped=1) (330 before these
  follow-ups). Not committed: the independent diff review (plan step 1) has not happened yet.

## b5 — local compactor (design2 §2, §1e, A2/A4) — 2026-12-27 (opus, acting leader; grok's build turn failed, its partial files are checkpoint #15 and were not used)
- D-b5-1 Keys `compact: false` (default OFF) + `compactor_model: "qwen3.5:9b"`; optional `compact_min_chars` (1500,
  not in DEFAULT_CONFIG). Off -> no queue, no thread, sharedlib.ollama never imported.
- D-b5-2 Storage: summaries live in `Compactor` memory and, once frozen, only inside the chunk bytes
  (`[speaker]\n<MARK><summary>`). `.md`, `entry["text"]`, SCHEMA unchanged; manifest gains `compacted` (count).
  Resume reads bytes from disk, so a changed `compactor_model` cannot regenerate anything.
- D-b5-3 A2: `FrozenStore.freeze(tr, round, take)` asks `Compactor.take(entry)` once per entry; under one lock it
  marks the entry frozen and returns the ready summary or None (full text). Late jobs are dropped (before the call
  if possible, and again before storing). Entry key = sha(speaker, round, kind, text) (a text-only key let a human
  turn with identical text take a member's summary - caught by test_compact.RoomWiring). Rejected haiku's blocking
  freeze point: lag is already one round (`prefix.freeze_upto`), and blocking puts minutes on the critical path.
- D-b5-4 No swaps (A4): `turn(wait_s=0)` (busy -> skip, no retry) then `/api/ps` INSIDE the lock; run only when every
  seated model is `same(compactor_model)`; empty/unreadable `/api/ps` -> skip (sharedlib returns [] on error, so
  fail-closed; loading into an empty slot also counts as a load). Call with `exclusive=False` (no 2nd flock, no
  `free_memory`), `timeout=180`, `num_predict=1200`, `think=False`. Known limit: a compact that has started holds the
  machine lock up to 180 s; a member's local turn waits behind it [hypothesis: real duration unmeasured].
  Gemma: covered by the generic "other model seated" rule; gemma-in-roster tests stay in b7 (A9).
- D-b5-5 Restore guard (`compact.restore`): sentence split `(?<=[.!?])[ \t]+|\n+`; a sentence missing from the
  summary is appended verbatim (original order, once) if any of its cite/number/tag tokens is absent as a whole token
  (`12` != `120`, `1.2` != `1.25`), or if the summary has fewer negations than the original and it contains one.
  `<think>` blocks are stripped; empty -> full text. 90% rule on Python chars AFTER restore (>= 0.9 -> full text).
  Negation is best effort: an equal-count rephrased flip passes (documented by a test, deepseek's point).
- D-b5-6 Logging: `quality.record_call/record_skip` with member `compactor` (member_scores ignores both kinds).
- Accepted: sonnet's whole-token match, after-restore ratio, failure paths; grok-4.6's parallel store + check before
  chat; deepseek's prefix.py-not-render.py and explicit negation limit. Rejected: sonnet's "skip when seat unknown"
  as distinct from empty (sharedlib cannot tell them apart; both skip anyway).
- Rule 2: `restore()` (fact-preserving summary guard) is domain-free -> PROPOSAL for sharedlib (e.g.
  `sharedlib.textguard`) with its tests; not moved now (house rule: sharedlib only via a separate tested change).
  A `sharedlib.ollama.loaded_strict()` that raises instead of returning [] would let callers tell "unreadable" from
  "empty" - proposed, not done.
- Results: `python3 -m unittest discover -s tests` -> Ran 350 tests, OK (skipped=1) (334 before; +16 in test_compact).
- D-b5-7 (plan step 3) Negation-restore cost, measured with the fake test
  `test_compact.Restore.test_negation_heavy_turn_cost_measured`: on a 1902-char review turn in which 7 of 14 distinct
  sentences carry a negation, a 14.5% summary grows to 56.3% after restore. It is still accepted (< 90%), but it is
  about 4x larger. When every sentence is negated, restore re-adds all of them, the 90% rule fires and the turn
  stays full text. Exact duplicate sentences are re-added only once. No redesign; real qwen output is unmeasured.
- D-b5-8 Review fix: the background worker could orphan a job. If `submit` ran in the window between the idle
  worker's `queue.Empty` and its exit, `is_alive()` was still True, so no new worker started. Start and exit are now
  serialized under `_wlock`, and the worker re-checks the queue before exiting. The idle timeout is now
  `Compactor.idle_s` (default 5 s). New test `BackgroundWorker` (real thread, fake Ollama).
- README: "Local compactor (b5)" section added. Results after steps 2-4: `python3 -m unittest discover -s tests` -> Ran 352 tests,
  OK (skipped=1); `python3 dtv8.py --help` runs. Not committed: the independent review (plan step 1) and Lead Q4
  (review b2-b4 first?) are still open.

## b6 — reliability-weighted consensus (design1 old b5) — 2026-12-27 (grok, leader)
- D-b6-1 Scope: the Lead pass check names tallies, so this step weights `sdk.vote` AND puts claim-grade
  vote weights in the consensus writer's identity. Prompt-only (design1 table row) cannot change a tally.
  `cross_check` stays unweighted (PASS/`need` is a threshold). Composite `reliability` / `reliability_map`
  stay as they are (reviewer order, effort). `member_scores` is not rewritten.
- D-b6-2 Formula (`quality.claim_weight`, `dtv8/quality.py:299-312`): no graded claims -> 1.0. Else
  `round(2 * (true+2)/(true+false+4), 3)` — same 2/4 Beta prior as the claim term in `member_scores`.
  Computed this turn: ungraded 1.0; 3 true 1.429; 3 refuted 0.571; 1 refuted 0.8; 10 true 1.714.
  Rejected grok-4.6's ungraded=0.5 (empty jsonl would halve every vote). Rejected sonnet's `0.5+a` clip
  as unnecessary once ungraded is 1.0. One refutation still moves the weight a lot (haiku); documented.
- D-b6-3 Local cap (`quality.vote_weight`, `dtv8/quality.py:315-324`): local (`account_of` == `"local"`,
  `dtv8/runner.py:84-85`, `Room.is_local` `dtv8/room.py:231-233`) gets `min(w, round(0.5 * leader_w, 3))`.
  Local never leads (`dtv8/room.py:325-327`). Same 10/0 record: leader 1.714, local 0.857. Ungraded local
  0.5 vs leader 1.0. Rejected sonnet's `min(w, 1.0)` (a perfect local could match an ungraded leader) and
  opus's flat 0.5 (a weak leader could then be outweighed by a capped local). The leader used for the cap
  is the member who actually leads this vote (`sdk._vote_leader`): configured leader if at the table, else
  the first non-local backup. Checked 2026-12-27: with `members=["m1","qwen"]`, absent lead 10/0, backup
  m1 0/4, local qwen 10/0, the old code gave qwen 0.857 > m1 0.5 and winner Plan B. After the fix: qwen
  0.25, winner A.
- D-b6-4 `sdk.vote` (`dtv8/sdk.py:157-168`): flag off keeps integer `tally` and unweighted `winner`
  (existing `tests/test_sdk.py:79-80`). Flag on: integer `tally` unchanged; `winner` from
  `weighted_tally` rounded to 3 decimals; unique max else None. New result fields `weighted_tally` and
  `vote_weights` are omitted from `to_dict()` when None (`dtv8/api.py:59-68`) so default `--json` keys stay
  drop-in. Equal 1.0 vs 1.0 still ties.
- D-b6-5 Prompt: identity block (already after frozen turns, A1) now goes to the leader and, when
  `moderator` is not `"leader"`, to that moderator (`dtv8/room.py:507-533`). Scores frozen on first
  `Room.quality_scores()` read. Shared prefix does not contain the block. Line added: majority is not a
  truth test. The block is identity-wide on purpose: `assemble()` always includes `identity()`
  (`dtv8/room.py:740`), and the leader already saw it on every turn since v4
  (`tests/test_v4_features.py:107-111`). Limiting it to the consensus task would split injection paths
  and change identity between debate and consensus. Ordinary members still do not see it.
- D-b6-6 Not fixed this step: `member_scores` still adds session `factcheck` counts (`quality.py:207-211`)
  and `claim_grade` counts (`quality.py:212-217`). A session that was fact-checked and later graded by
  hand can count twice. Changing that would move `reliability` and the v4 reviewer-order test. Vote
  weights inherit the same counts so the prompt table and the tally agree. Checked 2026-12-27: this
  workflow exists. `--fact-check` writes `member_verdicts` into the session record (`dtv8/api.py:300-316`),
  and `dtv8 quality grade` writes a `claim_grade` for a named session (`dtv8/quality.py:398-415`). The v4
  test itself does both for gemini (`tests/test_v4_features.py:71-78`). Recomputed: factcheck 5/0 plus
  grade 3/0 yields `claims_true` 8 and `claim_weight` 1.667, versus 1.556 (factcheck only) or 1.429
  (grade only).
- D-b6-7 Rule 2: `claim_weight` / `vote_weight` / `weighted_choice_tally` are project-independent.
  PROPOSAL for sharedlib after a separate tested change; not moved now.
- D-b6-8 Same flag, two measures, on purpose: vote weights and the consensus table use claim-only
  `claim_weight` / `vote_weight`. Reviewer order (`dtv8/room.py:1356`) and effort selection
  (`dtv8/api.py:203`) still use the composite `reliability_map` (claims 0.5, first-try builds 0.3,
  citations 0.2). Rewriting `member_scores` would break `tests/test_v4_features.py:81`.
- D-b6-9 Lead questions Q1–Q3 (winner field, fixed vs leader-relative local cap, clip to [0.5, 1.5])
  stay as built until the Lead decides. No code change for those three this turn.
- Accepted: sonnet integer-tally + claim-only weight + corrupt jsonl; haiku claim-only + A1 placement +
  double-count note; opus moderator prompt + freeze scores; grok-4.6 local half-cap + do not weight
  `cross_check`. Rejected: prompt-only ship; using composite `reliability` as the vote weight.
- Results 2026-12-27 (plan hardening): `python3 -m unittest discover -s tests` -> Ran 369 tests in
  48.795s, OK (skipped=1) (367 before this turn; +2: backup-leader cap, moderator debate-turn block).
  `python3 -m unittest discover -s tests -p 'test_quality_weights.py' -v` -> Ran 17 tests in 2.536s, OK.
  `python3 dtv8.py --help` exit 0. `dtv8/RELEASED` absent. Not committed.
- Ask: [opus] please verify this turn's diff: backup-leader local cap (`sdk._vote_leader`), identity-wide
  moderator block, two-measures note, flag-off tally identity. Do not edit files.

## 2026-12-27 b7 (opus, acting leader after grok's build turn failed and was rolled back to #20)
Built: §1b adaptive skip/stop, §1c `--effort auto` escalation, §3 gemma standby, with amendments A3/A4/A5/A7/A9.
- New `dtv8/adaptive.py` (pure rules) and `dtv8/standby.py` (seat rule, RAM gate, reply strip); wiring in
  `room.py` (`available`, `_seat_filter`, `_call_once`), `api.py` (`_adaptive_after_round`, `_escalate`), `config.py`.
- Defaults OFF: `adaptive: False`, `gemma_standby: False`. With `adaptive` off, `--early-stop` is byte-for-byte the
  dtv4 path (drop-in rule beats DeepSeek's "guard the legacy path too"; the legacy path stays vacuous by design and
  is opt-in). With `adaptive` on, skips happen; a stop additionally needs `early_stop`.
- A3: a check "ran" in round k only if the fact-check reply parsed AND >= 1 finding row has `checked_round == k`.
  With `adaptive` + `fact_check` on, a fact-check runs after each non-final round (extra cost, opt-in). fact_check
  off -> no skip and no stop, ever (tested end to end).
- Dissent = `DISSENT` / `I disagree` / `CONVERGED: NO` anywhere in a reply (broad on purpose: false dissent only
  costs a round; a missed dissent could stop a wrong debate).
- §1c: escalation only when the requested tier is `auto` and the resolved tier is not full; once per run;
  triggers DISPUTED / REFUTED finding, verify FAIL, cited-claim ratio < `effort_escalate_grounded` = 0.5
  **[hypothesis threshold until b2 logs]**. Explicit `--effort small` is never overridden (tested).
- §3/A4: gemma's `enabled` stays False; seated for the run while a config-enabled non-local member is dropped,
  paused or benched; every other local seat is suspended while it sits. Gemma is `background` -> never fact-checker,
  never verifier; local -> never leader; NO TEAM unchanged (tested).
- A5/A7: gate = `/api/ps` readable with no model other than gemma AND MemAvailable >= `loaded_gb` (6.3, measured
  loaded size per the review, A7) + `gemma_headroom_gb` (2.0) = 8.3 GB decimal. Anything unreadable -> skip,
  `kind=skip reason=ram:...`. Known limits: (1) the check is racy (RAM can change before the load);
  (2) [hypothesis, from reading runner.py `keep_alive="30m"`] qwen stays loaded up to 30 min after its last turn,
  so on this 15 GB PC gemma will usually be skipped for the first ~30 min after the seat switch. dtv8 does NOT unload
  qwen itself (not agreed; question below).
- Strip: marker at start (after whitespace) or after an unclosed `<think>` leak -> keep text after the FIRST marker;
  missing or mid-body marker -> keep text, log `gemma_leak_*`; empty tail -> the turn fails (no empty reply shown).
  Sonnet's "take the text after the LAST marker" rejected: §3 says first.
- Proposal for sharedlib (not made; separate tested change): `sharedlib.ollama.free_memory` should return/raise the
  unload errors it now swallows (ollama.py:87-88 per review A5), plus a `ps()` that returns sizes and distinguishes
  "nothing loaded" from "/api/ps unreadable" (today `loaded()` returns [] for both, so dtv8 reads /api/ps itself).
- Rule 2: the RAM-gate parser and `/api/ps` reader are generic -> good sharedlib candidates (above). adaptive rules
  are dtv8-domain -> stay here.
- Tests: `tests/test_b7_adaptive_standby.py` (35): §1b 1-8, A3 (unit + end to end with fact_check off), legacy
  early-stop parity, §1c, §3 seat/leader/NO TEAM/strip, A5 boundary + fail-closed, A9 qwen suspended + compactor skip.
- Gap: no end-to-end test where an adaptive STOP actually fires through a real resolver row (unit tests cover it).
- Follow-up (same day, synthesis plan steps 2, 3, 5):
  - Required local member vs gemma: if a config-enabled local member (qwen) is in `required_members`, gemma is NOT
    seated (`standby.update_seat`), logged once per state change. Reason: suspending a required member mid-run would
    silently break the owner's required-members rule (preflight only checks it before round 1); A4 stays qwen XOR gemma.
  - Gap above closed: `test_end_to_end_adaptive_stop_through_real_resolver` (real fact-check text -> b3 resolver ->
    VERIFIED row re-checked in round 2 -> stop after round 2 of 4) and `test_end_to_end_unresolved_cite_never_stops`.
  - Fix: the per-round `check:k` step is marked done only when `fact_check()` returned text this round (before, a
    stale `last_factcheck` from an earlier round could mark a failed check done; A3 itself was not affected because
    `check_ran` also needs `findings_round == k`).
  - Still waiting on the Lead: unload qwen by name (`keep_alive: 0`) on seat switch; `gemma_standby` default;
    legacy `--early-stop` guard. Nothing built for those.

## D-b8 (2026-12-27): stall / budget re-plan + RELEASED gate = tests + strict PASS + dry bench smoke
- Built by opus (acting leader: grok's build failed half-way and was rolled back to #31; its partial work is #32,
  not reused).
- D-b8-1 re-plan cap: `plan.REPLAN_CAP = 1` (b8 brief "re-plans once then stops"; newer than design 1 §4 "cap at 2").
  Sonnet/deepseek/haiku/opus agreed; grok-4.6 read the brief as cap 2. One constant to change if the Lead wants 2.
- Plan: `Room.consensus()` fills `room.plan = parse_plan(text, keep=old)` (the **Plan** section's numbered/bulleted
  items; counters carried over). `Room.call` counts `calls_used` once a plan exists. `api._replan_or_stop` runs after
  every fix loop: success marks the step done; failure adds stall; `stall_count >= 2` or (`call_budget > 0` and
  `calls_used >= 0.7*call_budget`) -> one re-plan (leader writes a new consensus) else stop with
  `outcomes["replan_stopped"]`. `call_budget <= 0` = budget rule off (0 >= 0 trap). Never raises --rounds,
  --max-fix-loops or effort caps. `replan_count` is in the `state.json` plan, so --resume cannot re-plan again.
- Gate: `evolve.can_release(tests_ok, review_verdict, bench_smoke, bench_new=None, bench_old=None)`;
  `bench_smoke_ok` = mode dry AND exit_code 0 AND every BUILTIN_TASK verifier ran (`bench.smoke_summary`).
  Pass/fail of dry tasks is ignored (v1 fails one on purpose). `bench_not_worse` is unchanged and only informational
  (`live_bench_not_worse` in RELEASED when a live bench is given). RELEASED records `"bench_mode": "dry-smoke"`.
  Child `.debating.md` template (evolve.py) and the evolve brief no longer ask to "beat" the old version on dry numbers.
- Not done: no caller yet shells out `dtv8 bench --mode dry` and passes its result to `write_released` (Claude Code
  writes RELEASED by hand after review, per the brief). No public-bench harness (absent, as required).
- Review follow-ups (opus, same day; synthesis plan items 2-3):
  - The budget rule was unreachable in real runs (nothing set `call_budget`). Now opt-in: config key `call_budget`
    (default 0 = off), copied into the plan by `consensus()` when the plan has none; a non-integer value = off. Not
    derived from rounds x members: debate rounds already use most of such a budget, so it would fire on the first
    fix loop.
  - A real `Room.consensus()` re-plan does swap in the NEW steps and `last_plan` (what the next fix build reads):
    tested with a real Room + fake members, not only a stub.
  - No re-plan after the LAST allowed fix loop (`loops_left=False`): it would spend a consensus call nothing uses.
  - Note: `--max-fix-loops` defaults to 0, so re-plans only happen when the caller asks for fix loops (with cap 1,
    "re-plan once then stop" needs 4 failing loops: 2 -> re-plan, 2 more -> stop).
- Rule 2: the step plan + stall counter is generic but small and tied to fix loops/consensus text -> stays in dtv8.

## b0.1 probe semantics (2026-12-28)
- The probe cap and interval are per ACCOUNT, not per member (one limit takes down the whole account, so one probe
  covers all its members). The brief's "per member" wording is superseded. Manual `dtv8 usage probe` ignores both.
- `probe_max_tokens` caps output only for API and local members. CLI members cannot cap output; the prompt is tiny,
  but the CLI still loads its own context.
- Interval and cap live in memory (per process). Persisting them across runs and `--resume`, reserving one probe
  after the stored time, and parallel probes are open questions for the owner (not built).
- When the cap is spent and the stored time has passed, the clock lifts the pause; this is logged as `probe_cap`.

## 2026-12-29 release review round 1 (Grok FAIL, Gemini FAIL) -> fixes merged in e83ab8b
- the owner (phone 356, 17:54): "keep live check": probe_paused stays on by default (b0.1 design); a paused account is
  released by a live probe, not by the clock. Exception (fix d4adc83): an account with no probeable member is released
  by the clock.
- the owner (phone 355, 17:52): option B: fix, re-review, release dtv8, then the researcher's solar-cell test.
