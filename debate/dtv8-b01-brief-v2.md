# dtv8 b0.1: live probe of paused members (BUILD step)

the owner 17:44: "the runner should not check the time it should check the actual model if it is online or not because I can manually fix it".
Today a member that hits a usage limit is paused until the stored reset time (`dtv8/usage.py`, `room.is_paused` used in `room.py:225`, `standby.py:122`, `doctor.py:106`). If the owner fixes it earlier (new plan, top-up, re-login), dtv8 keeps skipping it until that time.

## Build
1. When a member is paused, dtv8 sends ONE cheap real probe call (tiny prompt, small output cap, short timeout) at the start of each round, and no more often than a configurable interval (default 10 min, config key, per-run override). If the probe answers normally, clear the stored pause and let the member rejoin; log `kind=probe_ok`. If it fails with a limit message, keep the pause (update the reset time if the message gives a new one); log `kind=probe_fail`. Any other error: keep the pause, log it, never crash the run.
2. The stored reset time stays as a fallback: when it passes, the member is also probed (not silently trusted).
3. `dtv8 usage probe [account|--all]` runs the probe by hand and prints the result.
4. Probes count against usage: record them in quality.jsonl like other calls, and cap at N probes per member per run (config, default 6).

## Rules
- GENERIC ONLY (the owner 22:57): dtv8 becomes an MIT open-source framework. No member/vendor names in logic. The probe uses the same call path every member already uses (cli/api/local); per-member differences only from config.
- Never type passwords, never open login pages; a probe is a normal model call only.
- Old version folders (dtv7) untouched. Tests for: probe ok clears pause, probe limit keeps pause + updates reset, other error keeps pause, interval and cap respected, manual command, no probe when the member is not paused. Full suite must pass.
- Out of scope: catch-up note for rejoining members (b0.2), usage capture (b0.3), anything D8.

## v2 (2026-12-28 00:04): the owner's rulings (boss trio Claude+Grok+Gemini recommended, the owner said yes)
These settle the open points of attempt 2. Reviewers must NOT FAIL a build over a preference these rulings or the brief
do not cover: list it as a question for the owner instead. FAIL only for broken tests, violated rulings or real bugs.
1. The probe cap and interval are per ACCOUNT (a paused account), not per member.
2. When the cap is used up, the account STAYS paused. It gets exactly one extra probe when its stored reset time passes
   (edge-triggered: once per stored reset time, not every round). The clock never clears a pause by itself.
3. A manual probe (`dtv8 usage probe`) always runs, ignoring cap and interval, and is logged to quality.jsonl.
4. Errors (timeouts, network, unknown) count toward the cap.
5. The probe uses the member that caused the pause: store `paused_by` with the pause and probe with that member;
   if unknown, probe the account's first enabled member. A reply clears the pause for the account.
6. A "not logged in / 401" error keeps the pause and counts toward the cap, but never benches the account forever,
   so a re-login is picked up by the next probe.
7. `is_paused()` is a pure read (no state change); `doctor`, `dashboard` and `standby` never clear a pause.
8. Probe calls: tiny prompt, short timeout, no tools; an output cap where the member type supports it (generic config key,
   no vendor-specific branches). Non-Claude token capture is b0.3, out of scope here.
