# dtv8 backlog (the owner via PhoneLink, 2026-12-27; recreated 22:35 after the 17:50 copy went missing)
1. 17:44 Probe paused members (a live "are you online?" call) instead of trusting the stored reset time; the owner can fix a member by hand.
2. 17:48 A member that rejoins gets a catch-up note: what happened in the rounds it missed.
3. Security review: `agy ... --dangerously-skip-permissions` in dtv8/config.py (inherited from dtv7) - team decides keep/limit/remove.
4. 22:55 (chat) D8 must cover MEMORY too: everything we send the members as memory/reminders (team-memory retrieval block from memory.py, frozen history chunks, findings, checkpoint/turn-focus notes) is rendered in D8 when lang is on, not only the live debate turns. "d8 is not good enough when it comes to memory" -> design D8 memory forms (claim status, cite, session, expiry) as part of the language. Keep English stored alongside for search (FTS), checkers and the owner.
5. 22:57 (chat) RULE for all dtv8 design: generic, never model-specific ("our solutions must be generic, it will be an open source framework, MIT"). No hard-coded member names/vendors in logic; per-member differences come only from measured capabilities or config (e.g. lang turned off by a generic rule when a member fails the D8 read-back probe or its context is too small, not "Qwen off"). License: MIT.
6. 23:00 security review of commit 06fec91 (PhoneLink assistant drafts):
   a) drafts/models/gemini*.json copy `agy --dangerously-skip-permissions` into build_cmd (same as item 3; drafts are not loaded by code yet). Fix together with item 3: strict settings allowlist or a sandbox, no skip-permissions.
   b) dtv8/modelfiles.py picker server (`dtv8 team`) serves the page WITH the write token on GET / to any requester and does not check the Host header (DNS-rebinding risk). Fix: check Host is 127.0.0.1/localhost:<port>, require ?t=<token> (compare_digest) to load the page, print the URL with the token. Do NOT edit while dtv8-b01 is building in the same tree; fix right after b01.
   c) drafts/models/gemini.json + gemini-hydrogen.json debate_cmd allow read_file(/) without deny rules. At load time config.normalize (config.py:277-309) adds the secret-folder denies, and apply_model_files runs before normalize, so the loaded command is protected; the narrower path-scoped allow was rejected because headless agy failed with it (config.py:63). Still: write the deny rules into the draft files too, so the files are safe on their own (open-source users may load them another way).
7. DONE 2026-12-29 (merge 4eb7b86: `--brainstorm`, design round debate/trio-brainstorm-20261229/, live-tested; resume of brainstorm sessions still to do). 23:46 (chat) BRAINSTORM mode, not only debate (the owner: "i want this debate team not just debate, also brainstorm").
   Proposal: `--mode brainstorm` = diverge first (each member generates many ideas, no criticism; later rounds build on / combine
   others' ideas; ideas get #ids in the ledger), then converge (cluster, score on stated criteria, debate the top few, vote).
   Output: ranked idea list + the reasons, not one answer. Still one job (the team's job = find the best answers);
   web search and test sub-projects stay in the Researcher project. Generic, no member-specific logic. Needed by the Researcher
   (proposing new structures). Fits after b0.3; team designs it in its own design round.
8. 00:06 (chat) D8 becomes its OWN open-source MIT project (the owner), usable by the debate team and any other agent team.
   Boss trio decision (Claude+Grok+Gemini, 00:08): keep everything as is now. D8 = a LIBRARY ~/swhouse/libs/d8 (own public MIT
   repo, PyPI name e.g. `d8-lang`, `import d8`; check the name is free), same pattern as claude_cli, not sharedlib. Created
   ONLY if the b0.5 gate passes (Gemini: after brainstorm settles the grammar); b1 lang.py is born there, not in dtv8.
   Library: codec (encode/decode/validate, structured parse errors for repair/fallback), codebook versioning + hash,
   system-prompt renderer for the codebook, multi-tokenizer cost tool, generic typed schemas with (d8, en) envelopes
   (callers register their own forms, e.g. dtv8 memory items), caller-supplied ledger, no room/member/vendor names,
   English decode part of the contract. Public fixtures generic/anonymized; dtv8's 20 real turns + live runs stay in dtv8.
   dtv8 keeps a thin adapter (lang flag, render, English fallback). Gate fails -> no lib, no lang.py.

DONE 2026-12-28 21:15 (Claude): items 3 + 6a. Canary (live agy, fake key folder): agy deny rules + --sandbox block its
file tools but NOT shell (`cat`/`cp` leaked); without --dangerously-skip-permissions headless agy can't write at all.
Fix = OS level, generic: runner.isolate_build wraps every WRITING call in bwrap with a tmpfs over each SECRET_DIR (never
over the project). Verified live: agy (secret hidden, build ok), Claude via claude_cli (build ok), Grok (build ok; its
shell sees the sandbox mounts). 6b, 6c, mid-edit hand-off: DONE 7404c44.
DONE 2026-12-28 22:37 (Claude): item 2 catch-up note. room.catch_up(name): rounds the member did not speak in since its
last turn (or since the start), who spoke, first line of consensus/build/verify/system/human entries; in the member's own
prompt next to findings (shared prefix unchanged); catchup / catchup_max_bytes (1500) in config. tests/test_catchup.py.
Also 22:33: Opus failures were claude_cli picking 2-backup (no Opus on that plan) -> claude_cli skips account@model 12 h (07fe881).
PARTLY DONE 2026-12-28 23:06 (Claude): item 4 + roadmap b2. d8lang v0.1.0 has a working codec (b1, public repo). dtv8:
`lang` flag (off by default; off = byte-identical prompts, checked against the previous commit's bytes), dtv8/lang.py
adapter: D8 codebook in the shared prefix; team memory and findings written as D8 memory lines BY CODE (no model call,
always valid D8, English kept in the DB/rows). Live read-back: Sonnet and Grok 4.7 answered 4/4 questions on D8 memory.
STILL OPEN (b3): member messages + frozen history in D8 need an encoding call per message (cost/latency to measure).
DONE (Claude, see wlog time): b3 option A per boss trio (debate/trio-b3-20261228.md). lang.FrozenEncoder: lang_frozen +
lang_encoder (member); start probes once in the background at round 1 (planned rounds < 3 -> off; encoder must pass 3
generic fixtures at median <= lang_max_ratio 0.85; EVERY active member must pass the 4-question read-back, graded
exactly); turns >= lang_min_chars encoded in the background; frozen rounds use checked D8 ([D8] mark), English
otherwise; transcript/.md log stay English; sidecar <session>.d8.jsonl has en + d8 + problems per turn; compact is
ignored when lang_frozen is on. Off = byte-identical (sha checked against previous commit). NEXT: the A/B experiment
(multi-round tasks, arms English / terse (compact) / D8-at-freeze, wall time primary) before any default-on.
DONE (noted 2026-12-29 by Claude): item 1 was built in b0.1 (room.probe_paused + probe.py: one tiny live call per paused
account; lifts the pause on an answer, moves the reset time on a limit reply; commit 6ac99a1 "b0.1 reviewed").

## From release review round 2 (2026-12-29, both PASS; non-blocking)
- --set: fractional value for an int key is kept as float; nan/inf crash int() (exit 1); str keys coerce "123"/"true".
- doctor's stand-in is_paused still shows a clock-released unprobeable account as paused.
- Prober.can_probe ignores dropped members (mixed account: dropped probeable + active unprobeable stays paused).
- build_hide_dirs only read per member, not from top-level cfg; standalone secret FILES are not hidden (dirs only).
- voice (claude_cli) and API build turns are not wrapped in bubblewrap (off the default writing path today).
