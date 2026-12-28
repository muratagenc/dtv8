# DTV 8 plan: model files, team picker, open-source framework

Written 2026-12-27 from the owner's PhoneLink messages (confirmed with "Do it"). PLAN ONLY. No code has been changed.
Status: draft. The debate team reviews the design before anything is built (house rule: team at every step).
This plan sits next to the main DTV 8 work (the invented agent language, rounds r1-r3 in `debate/`). It does not replace that work.

## What the owner asked for (his words, cleaned up)
1. "All models need to be configured through JSON files": where each model is, its keys, and any username or password it needs.
2. Works with **paid models and local models**.
3. "A simple local HTML file" that updates the team data live and lets the user **pick which models are in the team**.
4. "Team members plus their roles."
5. Compatible with the current setup (DTV 7 config).
6. Future: the debate team becomes a **framework other people can use for their own agents**, released as
   **open source on GitHub**.

## 1. Model JSON files (one file per model)
- Folder: `~/.config/dtv8/models/<name>.json`. This is private, outside the repo, and chmod 600.
- The repo ships only `examples/models/<name>.example.json` files with blank secrets.
- Fields are taken from today's `TEAM` dict in `dtv8/config.py`, so nothing is lost:
  ```json
  {
    "name": "qwen",
    "label": "Qwen 3.5 9B (local)",
    "kind": "local | paid-api | cli | web-seat",
    "type": "api", "api": "ollama",
    "base_url": "http://127.0.0.1:11434",
    "model": "qwen3.5:9b",
    "debate_cmd": [], "build_cmd": [],
    "auth": { "api_key_env": "", "api_key": "", "username": "", "password": "" },
    "limits": { "timeout": 2400, "num_ctx": 6144, "max_context_chars": 3000 },
    "hands_on": false, "tools": false, "enabled": true,
    "install": "ollama pull qwen3.5:9b"
  }
  ```
- Secrets: an `auth.*_env` field that points to an environment variable or keys file is the preferred way. Plain
  values are allowed only in the private folder. The loader refuses to start if a secret-bearing file sits inside a
  git repo or is readable by other users.
- A JSON Schema file (`schema/model.schema.json`) checks every file on load and gives clear error messages.

## 2. Team members and roles
- File: `~/.config/dtv8/team.json` (example in the repo: `examples/team.example.json`).
  ```json
  {
    "leader": "grok",
    "leader_backups": ["opus", "sonnet"],
    "members": [
      { "model": "grok",  "role": "leader" },
      { "model": "opus",  "role": "senior-reviewer" },
      { "model": "qwen",  "role": "local-reviewer", "standby": false }
    ]
  }
  ```
- Roles come from a role list (`roles.json`: leader, senior-reviewer, critic, fast-checker, local-reviewer,
  standby, outside-critic...). Each role holds the role text that DTV 7 now hard-codes in `TEAM[...]["role"]`.
  A member may add free text on top. **Open question for the owner:** fixed list only, or fixed list plus free text? The
  default suggestion is list plus free text.
- Existing safety rules stay: local-only teams = NO TEAM stop, Gemma = standby only and never leads, and the
  out-of-usage probe and rejoin catch-up items in the DTV 8 backlog.

## 3. Local HTML team picker
- One file, `picker/index.html`, served only on 127.0.0.1 by a small `dtv8 picker` command. It gets a tab in the
  All Bots console (8765) per house rules, not its own window app.
- It shows every model file with its status (online, out of usage, off) and kind (paid or local). A tick box adds a
  member to the team and a dropdown sets the role. Saving writes `team.json` atomically and keeps a backup.
- It refreshes live (polling or server-sent events) when files or member status change.
- Secrets are never sent to the page. The page shows only "key set / missing", and it has no cloud calls.

## 4. DTV 7 compatibility
- If `models/` and `team.json` are missing, DTV 8 reads today's `config.json` (TEAM + roster + leader) exactly as
  DTV 7 does.
- `dtv8 models import` turns the current `config.json` into model files plus `team.json` (one-time and reversible,
  with the old file backed up).
- `dtv8 models export` writes the old format back, so DTV 7 and other tools keep working.
- DTV 7 (RELEASED, the live `team`) is not touched. All of this work happens in `projects/dtv8` only.
- Tests: round-trip import/export equals the original config, the loader matches the old `TEAM` for every member,
  and schema errors are reported.

## 5. Open-source framework on GitHub (future goal)
- **Core library:** the debate loop, roles, voting, memory and checkpoints. It knows nothing about the owner's bots.
- **Adapters:** one small interface per model kind (CLI, OpenAI-compatible API, Ollama, web seat). A new model is
  just a JSON file, with no code change.
- **Agent hook:** `team.ask(question) -> result`, plus a CLI, so anyone's agent can call the team.
- **Kept separate:** the owner's keys, team, accounts, `~/.config` and project-specific code never go into the repo.
  The public repo is a clean copy (new history) and never a push of this folder's `.git`.
- **Before the first push:** a secret scan (e.g. gitleaks) runs in a pre-commit hook and in CI, the repo is checked
  for private paths and names, and the owner gives an explicit yes (AGENTS.md rule 5; build-missing-tools memory:
  GitHub account muratagenc, confirm each publish).
- **Needs:** a license (MIT or Apache-2.0, the owner picks), a README with quick start, "add a model" and "plug in your
  agent" guides, example team, version number, tests in CI, and a CONTRIBUTING file.
- Possible later: a PyPI package.

## Open questions for the owner
1. Roles: fixed list only, or list plus free text?
2. Paid models: house rules say Claude only through claude_cli and no paid AI APIs for the owner's own use. Should the
   framework still *support* paid API adapters for other users, but leave them off in the owner's setup? (Suggested: yes.)
3. Passwords in JSON: is it OK to keep them only in the private `~/.config/dtv8/models/` folder (chmod 600), with
   environment variables preferred? Claude still never types the owner's passwords into login pages.
4. License: MIT or Apache-2.0?
5. Order: does this come after the agent-language work (r3 questions still open), or alongside it?

## Shared library check (house rule 2)
The JSON model loader, schema check and secret scan are not tied to debates. They are candidates for
`libs/sharedlib` (with tests). The team picker page and roles stay in dtv8. The team decides at design time.

## Next steps (each needs the owner's OK)
1. Team design round `dtv8-framework-design` (design only, brief based on this file).
2. Build steps: b1 schema + loader + import/export (with tests), b2 team.json + roles, b3 picker page + console tab,
   b4 framework split (core vs. the owner's config), b5 open-source prep (license, docs, secret scan). No push until
   the owner says yes.
