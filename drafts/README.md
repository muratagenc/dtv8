# DTV 8 drafts: model files, team + roles, picker page (DRAFT 0.1, 2026-12-27)

the owner confirmed via PhoneLink: "draft the model JSON format, the team and roles file, and the local HTML picker".
Based on PLAN-framework.md. DRAFT ONLY: dtv8 code does not read these files yet, and nothing in DTV 7 changed.

- `models/<name>.json`: 20 files, one per member, made from today's ~/.config/dtv8/config.json (same as dtv7's).
  Kinds: local (qwen, gemma), cli (Claude, Grok, Gemini/agy, Codex), web-seat (chat sites), paid-api (deepseek).
  Secrets are never stored. Files hold only env-var / keys.txt NAMES (`auth.*_env`, `routes[].api_key_env`). The schema rejects `api_key`/`password`/`token`.
- `roles.json`: 16 roles. The role text that DTV 7 hard-codes per member is now shared by role id.
- `team.json`: leader grok, backups, required members (grok, grok-4.6), and per-member `in_team`, `role`, `standby` and `extra_role_text`.
- `schema/`: JSON Schemas for model and team files. All drafts pass them.
- `picker.html`: open it in a browser. Tick members, pick roles and the leader. It warns about the safety rules (NO TEAM when only
  local models are picked, standby/Gemma never leads, required members missing) and saves a team.json download. When
  `dtv8 picker` exists (127.0.0.1 only), the page refreshes live every 5 s and saves with PUT (server keeps a backup).
- `make_drafts.py`: regenerates everything from the config: `python3 -I drafts/make_drafts.py`.

Open questions (from PLAN-framework.md): fixed roles or roles + free text (drafted: both); license; order vs language work.
Shared-library check (rule 2): the model loader + schema check + secret refusal are generic -> sharedlib candidate at build time.
The picker and roles stay in dtv8. Next step: team design round reviews this draft, then build step b1.
