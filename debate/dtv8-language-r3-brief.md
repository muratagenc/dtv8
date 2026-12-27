# dtv8 design step r3 (dtv8-language-r3): a DENSE invented agent language - DESIGN ONLY

**Do not build, edit or create code or config files in this step.** Reply with design text only.
Project folder: ~/swhouse/projects/dtv8 (copy of released dtv7, commit 4fc8128, package `dtv8/`, own ~/.config/dtv8, no RELEASED).
This IS the dtv8 folder from the plan: r2's Lead question 1 is answered (no collision; use it).

## Read first
- debate/dtv8-language-brief.md (r1 brief: hard constraints 1-5 still apply)
- debate/result-20261227-dtv8-language.json and result-20261227-dtv8-language-r2.json (`consensus` field): r1 + r2 outcome.

## Owner answers (the owner, PhoneLink, 2026-12-27)
- 16:32: "it's not going to be a human language".
- 17:23: "the problem with the human language is ... so slow, the bandwidth is really low, so that is why we need to
  invent a new language." -> The PURPOSE is density: more meaning per token between agents. r1/r2's frames-around-
  English design does not meet it (r2's own numbers: dense line 196 bytes vs 185 English; toy samples ~10-25% smaller).
- 17:24, r2 questions: YES to 2 (raw language in `.state.json` + a `dtv8 lang show` command; `.md` transcript stays
  English), YES to 3 (100% atom keep-rate, drop the feature if fallback to English > 20% of turns, keep/drop after 3
  paired live runs), YES to 4 (spend a small amount of subscription usage on a one-off live probe per member before b1).

## Task
Redesign for density, keeping constraints 1-5 (no hidden channel: every message decodes deterministically to faithful
English for the owner; evidence atoms - file:line cites, numbers, negations, [unverified]/[hypothesis] tags - exact).
Consider at least: a shared codebook of debate moves/relations/common phrases in the CACHED shared prefix (A1, so its
cost is paid once per vendor cache), short symbolic payloads instead of English payloads, references to earlier claims
by id instead of restating them, and which vendors' tokenizers make which symbols cheap (measure with real token counts
where you can; mark [hypothesis] otherwise). Give a target: expected net token saving per member turn INCLUDING the
codebook cost, per vendor, and the b0.6 live probe design (what each member is asked, pass/fail).
Plan as build steps b1..bN for dtv8 (each one team run). End with 'Questions for the Lead' (or 'None').
