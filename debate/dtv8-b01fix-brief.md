# dtv8 b0.1 FIX step (2026-12-28): finish the live probe on the existing code

The probe code from b0.1 attempts 1-3 is already in the tree (commit 61688d4: dtv8/probe.py, tests/test_b01_probe.py, room.py,
usage.py, cli.py, doctor.py, api.py, config.py). Tests pass. Attempts 2 and 3 FAILED the strict review mainly on points the
brief left open. the owner has now ruled on them.

Do NOT start over. Read debate/dtv8-b01-brief-v2.md (the brief + the owner's 8 rulings) and change the existing code so it
follows every ruling exactly, with a test per ruling. Also fix the two real bugs from the review: (a) the dead
permanent-error clause in probe.py (limits.is_permanent_error is never True when is_limit_error is True); (b) a probe
must not run with workspace tools and should cap output where the member type supports it (generic config key).

Reviewers: FAIL only for broken tests, a violated ruling, or a real bug. Anything else = a question for the owner in the
synthesis, not a FAIL. Full suite must pass. Generic only (no vendor/member names in logic). Do not touch dtv7.
