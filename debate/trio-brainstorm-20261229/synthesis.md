# Brainstorm mode: boss-trio design round, 2026-12-29 (synthesis)

Answers: `claude.md` (Opus, no tools), `grok.md` (grok-4.7, read-only tools), `gemini.md` (gemini-4-carbon-high, no
tools, content inline). The first Gemini run (10:05) produced nothing: its prompt lacked "do NOT use any tools", so a
tool call was refused in headless mode. It was rerun alone at 10:28 with that line; the other two answers are from the
10:05 run. Each answered without seeing the others.

**Verdict: BUILD WITH CHANGES (3 of 3).** Nobody asked for a redesign. The diverge -> build -> converge shape, with
ranking in code and a moderator who cannot reorder it, is kept.

## Agreed by all three (adopt)

1. The leader is a normal member. Criteria come from the brief or config (`brainstorm_criteria`), else the defaults.
2. Read-only and tool-light: no web, no builds, no tests. `--brainstorm` with `--build`/`--verify` is a CLI error.
3. A hard cap on live ideas (Claude 30, Grok 24, Gemini 60). Ideas over the cap are rejected and counted, not
   silently dropped.
4. Fix the pinned-block eviction: "keep newest" hides the blind round-1 ideas during converge. Show every live idea
   in a compact form (id + short title); cap the length of each idea instead.
5. `SAME` merges need two independent marks (or a member who authored neither idea). A single mark is only a
   proposal, reported in the result. Original authors stay authors.
6. Tolerant parsing (`—`, `-`, `--`, `:` separators; ids with or without `#`/`i`), one exact example line in the
   prompt, malformed-line counts per member. Grok and Gemini add: retry a member once when a turn parses to zero.
7. Persist the ledger and rebuild it on `--resume` from the stored turns (deterministic ids).
8. A golden test proving debate mode is byte-identical when brainstorm is off (first test to write).
9. Cut from v1: D8 ledger rows, the moderator's "ranking looks wrong" note, the "ideas that merge well" section.

## Majority (2 of 3; adopt unless the owner says otherwise)

10. Converge in two steps when there are more than 12 live ideas: TOP votes on all (top 5 per member, no self-votes),
    then 1-5 scores per criterion on the top 12 (Grok, Gemini). Claude preferred approval votes only, with scores
    deferred to v2.
11. Adaptive rater floor, so 3-member rooms can still rank merged ideas: `min_raters = max(1, min(2, members -
    authors))` (Grok, Gemini).

## Single proposals (worth a look, not adopted yet)

- Gemini: mean-center each rater's scores (removes the advantage of a harsh rater whose own ideas are scored by
  generous peers); hide authors in the live ledger; `pro: ... | risk: ...` in SCORE lines; track "lineage lift" (share
  of top-5 ideas built in build rounds) in the study.
- Grok: run build rounds in parallel and blind as well, so speaking order does not decide what gets combined; the
  current debate round 1 is only partly blind (the leader speaks last).
- Claude: token-budget parity for the solo baseline; code checks that the synthesis covers exactly the ranked ids in
  order; define the result JSON schema (rejected ideas, rejected SAME, malformed counts).

## Measurement study

All three: a later study, not a v1 gate. Compare the team with the union of single-model lists at equal token budget,
on idea count, duplicate rate and blinded ratings of the top 5.
