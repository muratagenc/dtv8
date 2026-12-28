# DTV 8 future plan: the debate team as a framework for other people's agents

Written 2026-12-27 from the owner's PhoneLink message (confirmed with "Do it"). PLAN ONLY. No code has been changed.
Status: draft. It goes deeper on section 5 of `PLAN-framework.md` (model JSON files, team picker, roles), which it
builds on and does not replace. The debate team reviews this design before anything is built.

## the owner's goal (his words, cleaned up)
"Make this debate team a framework that people can actually use for their agents in the future."

## What "framework" means here
Anyone can do three things without reading our code:
1. **Describe their models** in JSON files (local or paid, CLI or API).
2. **Describe a team**: members, roles, leader and backups.
3. **Call the team from their own agent**: `team.ask(question)` returns a decision plus the reasons, votes and
   transcript. A CLI does the same thing (`debate ask "..." --json`).

## Layers (core knows nothing about the owner's setup)
| Layer | What it holds | Where it comes from today |
|---|---|---|
| core | debate loop, rounds, voting, leader handoff, memory/checkpoints, transcript format | dtv8/ debate code |
| adapters | one small class per model kind: CLI, OpenAI-compatible API, Ollama, web seat | member code in dtv8 |
| config | model JSON files, team.json, roles.json, plus a JSON Schema check | PLAN-framework.md §1-2 |
| entry points | Python API (`Team`, `ask`, `review`, `build_step`), CLI, optional local HTTP | dtv8 CLI |
| extras | team picker page, benchmark, safety checks (NO TEAM stop, standby-only rules) | dtv8 |

## Public API sketch (to be decided by the team)
```python
from debateteam import Team
team = Team.from_files("team.json", models_dir="models/")
result = team.ask("Should we merge PR 42?", rounds=2)
result.decision, result.votes, result.reasons, result.transcript_path
```
- Hooks for agents: `on_round`, `on_vote`, `on_error` callbacks, plus a "tool" wrapper so an agent framework
  can register the team as a single tool.
- Stable result JSON (same fields as today's `--json`), with a version number.

## Safety built in (on by default, not optional)
- A team of local models only cannot make final calls (NO TEAM stop), standby members never lead, and there are
  timeouts and token/usage caps per member.
- Secrets are only read from env vars or private files. The loader refuses keys that sit inside a git repo.
- No member gets shell or tools unless the team file grants it per member (`hands_on`, `tools`).

## Open-source release (only with the owner's explicit yes)
- New clean repo (fresh history). Never push this folder's `.git`. It holds no keys, private paths, names or
  `~/.config` contents.
- Before the first push, run a secret scan (gitleaks or a native scan), search for private strings, and get
  the owner's OK (GitHub account muratagenc, confirm each publish).
- Contents: LICENSE (MIT or Apache-2.0, the owner picks), README quick start, "add a model", "plug in your agent",
  example team with free/local models, CONTRIBUTING, CHANGELOG, tests in CI with fake members only.
- Later: PyPI package, docs site, more adapters from contributors.

## Steps (each needs the owner's OK)
- f0 Team design round `dtv8-framework-design` on this file + PLAN-framework.md.
- f1 Split core vs. the owner-specific code inside dtv8 (no behaviour change, all tests still pass).
- f2 Adapter interface + JSON config loader + schema (PLAN-framework.md b1-b2).
- f3 Public Python API + CLI + result JSON version, with examples.
- f4 Docs, license, example team, secret scan, CI.
- f5 Private dry-run: the owner's own bots use the framework as an outsider would (DTV 7 stays the live team).
- f6 Public release, only after the owner says yes.

## Open questions for the owner
1. Package/repo name? (ideas: `debateteam`, `agent-council`, `dtv`)
2. Python only, or also a local HTTP API so agents in other languages can use it?
3. License: MIT or Apache-2.0?
4. Should paid API adapters ship for other users but stay off in the owner's setup? (Suggested: yes.)
5. When: after the agent-language work (r3) or alongside it?

## Shared library check (house rule 2)
Candidates for `libs/sharedlib`: the JSON config loader and schema check, the secret scan, and maybe the adapter
interface. These are not debate-specific. The debate loop, roles and voting stay in dtv8 / the framework. The team
decides in f0.
