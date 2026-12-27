# dtv8 design step 1 (dtv8-language): an invented agent language — DESIGN ONLY

**Do not build, edit or create code or config files in this step.** Reply with design text only.

## Owner request (the owner, 2026-12-27 16:21 and PhoneLink, confirmed)
"We are going to upgrade the team in a way that all agents use a special language between them to communicate,
but that language has to be invented." The language does not have to be English. the owner must still be able to read
everything, so it needs an **English translation layer**.

## Lead decision on the language type (the owner, 2026-12-27 16:42, PhoneLink "Do it") — RERUN r2
Round r1 (`result-20261227-dtv8-language.json`, its consensus §6 question A) designed English payloads inside typed
ASCII frames and asked what "invented language" must mean. **Answer: an invented symbolic code, not English.**
- **Typed headers stay** (version + message type + fields, e.g. CLAIM / CITE / AGREE / OBJECT / PROPOSE / VOTE,
  parseable by plain code), but the **payload is an invented symbolic vocabulary + grammar**, not English
  sentences. Design that code: symbol set, word/operator list, how to express claim, negation, uncertainty,
  agreement/objection, reasons, references to other members' claims, and how unknown concepts are spelled.
- **English decoder:** a deterministic plain-code decoder (codebook + grammar) turns every message into faithful
  English for the owner and for every English-only reader (`entry["text"]` stays English, per r1 §2). No LLM translator
  as the source of truth. Anything that does not decode fully is rejected -> plain English fallback (constraint 1).
- **Evidence atoms are NOT encoded:** `file:line` cites, command output, numbers, code identifiers and
  `[unverified]` / `[hypothesis]` tags are carried verbatim inside the code (constraint 2); negation must be an
  explicit symbol that the decoder and the keep-rate check both see.
- This replaces r1's "payloads stay plain English" decision; keep r1's other findings (raw in `entry["d8"]`,
  header leak `D8/0` vs `D8v0`, `_NEG_RE` gap, measure on the API side, readers of `text`) unless the symbolic
  code changes them. Re-answer every question below for the symbolic code, including the token cost/benefit
  (the r1 bound assumed English payloads), the risk of a hidden channel, and which weaker models can follow it.
- Still open from r1 and NOT decided by this answer: question B (where raw code is shown) and C (drop
  thresholds). Propose a default for each; the Lead confirms later.
- Still DESIGN ONLY: no code, config or dtv8 folder in this run.

Per ~/grules.md §1 this is a new feature, so it will be built as **dtv8 in its own folder** (copy of released dtv7).
dtv7 stays untouched. This step only designs it; the brief lives in dtv7/debate because dtv8 does not exist yet.
Order after this: dtv8 -> tradebot5 (with the newest team) -> Excession.

## Read first
- r1 result `debate/result-20261227-dtv8-language.json` (field `consensus`), then `README.md` (how a debate works today), `decisions.md` (D-b1..D-b8), `debate/dtv7-design2-consensus.md`
  (token saving item 1, local compactor item 2: the language should fit with or replace these).
- `dtv7/room.py`, `dtv7/runner.py`, `dtv7/prefix.py`, `dtv7/compact.py`, `dtv7/evidence.py`, `dtv7/render.py`.

## Hard constraints (non-negotiable)
1. **No hidden channel.** Every message in the language must translate to English that the owner can read, and
   the translation must be faithful. A message that cannot be parsed/translated is rejected and the member
   re-answers in plain English (fallback), never silently passed on.
2. **Evidence rules survive.** `file:line` cites, command output, numbers, negations and `[unverified]` /
   `[hypothesis]` tags must stay exact through encode -> decode (same restore idea as compact.py's guard).
3. **Drop-in compatibility.** Same CLI flags, exit codes, `--json` fields and `sessions/*.md` transcript format
   (hub.py and metrics keep working). The language is off by default behind a flag/config key.
4. **Works across all vendors without training:** opus, sonnet, haiku, fable (Claude via claude_cli), grok,
   grok-4.6, deepseek, qwen (local), gemma standby, gemini (when back). Each learns it from a spec in the
   prompt only. No pip installs, no new paid APIs, no fine-tuning.
5. the owner, the human Lead, keeps writing and reading English. Consensus, plans and anything for the owner are English.
6. Tests use fake members only (no AI calls).

## Questions to design (answer each with a decision, the files it touches, and a fake-member test)
1. **Purpose and measure.** What is it for: fewer tokens, sharper/less ambiguous claims, faster consensus, or
   all three? How do we measure it against plain English (tokens per turn from design2 item 1a, consensus
   quality, citation keep-rate, `dtv7 bench --mode dry` smoke)? What result would make us drop the idea?
2. **Who invents it and how.** Options, at least: (a) a fixed, hand-designed codebook + grammar (e.g. typed
   message frames: CLAIM / CITE / AGREE / OBJECT / PROPOSE / VOTE with short fields); (b) the team invents v0
   itself in a dedicated session, then it is frozen and versioned; (c) it evolves per run (risky for constraint 1).
   Pick one and explain. Include a short sample: one realistic member turn in the language + its English.
3. **Grammar and vocabulary.** Tokenizer-friendly for all vendors (short ASCII tokens beat rare Unicode?
   mark this [hypothesis] unless measured), strict enough that **plain code** can parse and validate it.
4. **Translation layer.** Deterministic plain-code decoder (preferred, auditable) vs. an LLM translator
   (local qwen under the Ollama turn lock?). How is translation checked (round-trip test, cites/numbers restore)?
   Where does the English appear: transcript `.md`, `dtv status`, PhoneLink alerts?
5. **Fallback and drift.** What happens when a member writes invalid or half-English text, or a weaker model
   (haiku, qwen, gemma) cannot follow the spec? Per-member opt-out? Language version number in each message?
6. **Interaction with existing parts:** stable prompt prefix / cache (spec in the cached prefix?), compactor,
   evidence.py citation checks, fact-check, `sdk.vote`, early stop, quality.jsonl.
7. **Rule 2:** should the encoder/decoder/validator live in `libs/sharedlib` (other bots could use it) or stay in
   dtv8? Say yes/no and why.
8. **Build steps.** A numbered b0..bN plan for dtv8 (first step: create the dtv8 folder from released dtv7, own
   `~/.config/dtv8`, no change to dtv7), each step small enough for one team run.

## Deliver
A consensus document: decisions per question, a short language spec draft (v0) with 3 example messages and their
English, the dtv8 build steps, measured facts vs `[hypothesis]` clearly marked (cite papers only with arXiv ids
you are sure of, else tag `[unverified]`). Questions for the Lead only if truly undecidable.
