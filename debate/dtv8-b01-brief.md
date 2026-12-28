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
