# dtv8 release gate, 2026-12-29 (the owner: "yes, run it", phone 351)

- Unit tests: 540 OK (1 skipped) on 1aab630.
- `dtv8 bench --mode dry`: exit 0, all 3 built-in tasks verified.
- Strict reviews (independent of the builder): Grok FAIL, Gemini FAIL -> RELEASED NOT written. sharedlib.team stays on dtv7.

Blocking findings to fix (current-version bug fixes), then re-review:
1. Grok + Gemini: probe_paused default changes pause lifetime / gate+preflight exits vs dtv7; expired pauses stay
   "paused" in usage/doctor; custom CLI without probe_cmd is locked out after one limit.
2. Gemini: expired pause entries kept in room.paused make pause_account() a no-op (probe off / probe-cap 0 / resume).
3. Gemini: FrozenEncoder.start() only in round 1 -> resume at round >= 2 can hang (lang on only).
4. Gemini: brainstorm retry can double-ingest a malformed turn; BUILD prompt asks for "up to 1" when max_new = 0.
5. Gemini: modelfiles.py (unreviewed draft) replaces cfg["agents"] when one model file exists; --set exit code 1, no normalize().
6. Grok + Gemini: build isolation: claude_cli account folders not hidden; no fallback if bwrap fails to start;
   unresolved symlink paths for --tmpfs; API/voice builds not isolated.
