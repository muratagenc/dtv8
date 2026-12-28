# dtv8 overview (Claude Code, 2026-12-27 22:35) - for Grok's review
Project: ~/swhouse/projects/dtv8 (copy of released dtv7 + planned features). Goal (the owner): agents talk in an invented, dense, non-human language because human language is "slow, low bandwidth". If it works, a research paper.

Inherited from dtv7: debate rounds + leader synthesis + vote; fact-check of claims vs files/commands; build + test + fix loops; usage-limit pause with stored reset time; memory/compaction + shared prompt prefix; RELEASED gate (tests + strict review PASS + bench smoke); doctor/usage/quality/metrics/bench/dashboard/evolve; checkpoints, project lock.

Planned new:
1. Dense agent language D8 (1-token ASCII words, #id refs to ledger, atoms (cites/numbers/negations) verbatim, per-member on/off, English fallback after 2 failures, `dtv8 lang show`, .md transcript stays English).
2. Token+time accounting for all members (today only Claude).
3. Live probe of paused members instead of stored reset time.
4. Catch-up note for a member that rejoins mid-run.
5. Model JSON files + roles.json + team.json + local picker.html (drafts in dtv8/drafts/, PLAN-framework.md).
6. Security review of agy --dangerously-skip-permissions.
7. Later: open-source framework on GitHub.

Build order (team r3 consensus, debate/result-20261227-dtv8-language-r3.json "consensus"): b0.5 hand-encode 20 real turns (no AI) -> b0.6a usage capture -> b0.6 live probe -> b1 lang.py -> b2 lang flag (off = byte-identical prompts) -> b3 write text+d8, render d8 in unfrozen tail -> b4 checkers stay on text -> b5 fake A/B + release -> b6 3 paired live runs, keep/drop.
the owner's thresholds: 100% atom keep-rate, <=20% fallback, keep/drop after 3 paired runs.
Open questions to the owner: speed vs total tokens? minimum saving gate? members read D8 or only write? usage capture in sharedlib?
Known: r2 dense strings cost MORE Qwen tokens than English (62 vs 45); output is 5.4% of Claude tokens; Qwen fails 5/6 real calls at num_ctx 6144.
