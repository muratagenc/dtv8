# Brainstorm mode: draft design (backlog item 7) — for the boss-trio design round

Draft by Claude, 2026-12-29, for review by Claude, Grok and Gemini before any code goes into dtv8 main.
the owner (2026-12-27 23:46): "i want this debate team not just debate, also brainstorm". Needed by the Researcher
project (proposing new structures). Rules: generic (no member/vendor names in logic), MIT, off by default,
debate mode byte-identical when brainstorm is off.

## Goal
Output a RANKED LIST OF IDEAS with reasons, authors and dissent, not one answer. Same team, same room, same safety
(read-only by default; no build in brainstorm mode).

## Flow (`--brainstorm`, needs --rounds >= 3; cfg `brainstorm: false`)
1. **Diverge** (round 1, blind and in parallel, as debate round 1 is today): each member proposes up to
   `brainstorm_ideas` (default 5) distinct ideas, one per line:
   `IDEA: <short title> — <one sentence: what and why>`. No criticism of others in this round.
2. **Build** (rounds 2 .. R-1, sequential): members see the idea ledger (pinned block) and add up to
   `brainstorm_more` (default 3) NEW ideas that extend or combine others, citing parents:
   `IDEA from #i3+#i7: <title> — <sentence>`. Still no criticism. A member may mark duplicates: `SAME: #i4 = #i9`.
3. **Converge** (round R): each member scores every idea that is not a duplicate on the brief's criteria
   (from the brief; default: value, feasibility, novelty), 1-5 each, as `SCORE #i3: 4 3 5 — <reason>`, and names
   its top 3: `TOP: #i3, #i7, #i12`. Members may not score their own ideas (removes self-promotion).
4. **Rank** (code, deterministic): duplicates merged into the lower id (union of authors and parents); score =
   mean of criteria means over raters, with the number of raters; ties broken by TOP votes, then by id. Ideas with
   fewer than 2 raters are listed as "not enough ratings".
5. **Synthesis** (moderator, replaces the consensus): the top N ideas (default 5) in the code's order, each with the
   strongest reason for and against from the members' SCORE lines, the main dissent, and which ideas merge well.
   The moderator may not reorder the ranking; it may flag a ranking it thinks is wrong (shown as a note).

## Data
- Idea ledger in the room state (persisted for --resume): id `#iN`, title, text, author, round, parents, same_as,
  scores {rater: [v, f, n]}, top_votes. Parsed by code from member turns (line-anchored regexes, tolerant of
  bullets and bold). A malformed line is ignored and counted (reported in the result), never guessed.
- Pinned block `=== IDEAS (brainstorm ledger) ===` rendered like the findings block (byte cap; newest ideas kept
  when over the cap, with a count). With `lang` on, ledger rows can be D8 memory lines (`#i3 claim <title> | by
  gemini | src round 1`), built by code like findings today.
- Result JSON: `ideas` (ranked, with scores and raters), `synthesis`, `malformed_lines`, `duplicates`.

## Why this shape
- Diverge-then-converge is the standard brainstorming structure (separating generation from evaluation); blind
  round 1 avoids anchoring on the first idea; no-self-scoring and code-side ranking keep one loud member (or the
  moderator) from deciding the outcome.
- Reuses what exists: round loop, pinned-block rendering, moderator step, state persistence, the D8 memory renderer.

## Open questions for the design round
1. Scores (1-5 per criterion) or plain approval votes (pick top 3)? Scores give more signal but cost more tokens
   per member (k ideas x 3 numbers).
2. Cap on ideas: with 5 members x 5 ideas + 3 x 3 per build round the ledger can pass 50 ideas; scoring all of them
   is expensive. Option: converge in two steps (TOP votes first, then score only the top 12).
3. Should the leader have a special role (e.g. writes the criteria first) or be a normal member?
4. Web search and tests stay in the Researcher project (agreed 12-27). Confirm brainstorm mode stays tool-light.
5. Measurement for a later study: compare with the same models brainstorming alone (union of single-model lists)
   on idea count, distinctness (duplicate rate), and blinded expert/judge ratings of the top 5.
