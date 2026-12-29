## 1. Open Questions

1. **Scores vs. approval votes — Choice: Keep 1–5 criteria scores, applied to an approval shortlist (see Q2).**
   Plain approval votes flatten trade-offs Researcher needs (high novelty vs. high feasibility) and leave non-top ideas unranked. Criteria scores preserve multi-axis signal once pre-filtered.

2. **Cap on ideas — Choice: Two-step Converge when live ideas > 12; single-step when <= 12.**
   Scoring 50+ ideas in one turn wastes tokens, causes rating fatigue, and spikes malformed or omitted lines. Run a fast parallel `TOP` pass (top 5 per member) to shortlist the top 12 (keeping cutoff ties), then `SCORE` only those 12. Auto-skip step 1 when live ideas `<= 12` so small rooms pay no extra call.

3. **Leader role — Choice: Normal member (no special role).**
   Having one model write criteria first adds a serial turn and anchors the room to its framing [unverified whether `dtv8` maps "leader" to a member or moderator]. Set criteria via config/CLI (`brainstorm_criteria`) or defaults so all members stay symmetric.

4. **Tool-light mode — Choice: Confirm tool-light and read-only by default.**
   No web search, builds, or test runs. Mid-brainstorm tool loops spike parallel latency, complicate `--resume`, and cause premature filtering. Keep only debate mode's default read-only access [unverified] and leave validation to Researcher.

5. **Study measurement — Choice: Approve solo-union baseline, adding budget parity, blind judging, and lineage lift.**
   Match total idea and token budgets across solo and room runs, strip formatting and author cues before judging, and track **lineage lift** (share of top-5 winners created in Build rounds via `#iX+#iY`) to verify interaction beats independent lists.

## 2. Top 3 Flow & Data Flaws (and Fixes)

1. **Harsh-rater bias under no-self-scoring (Ranking / Gaming)**
   *Flaw:* Different models have different 1–5 rating baselines. Because members cannot score their own ideas, a stingy rater (by temperament or gaming) drags down every peer's raw average while its own ideas are graded only by generous peers—systematically winning.
   *Fix:* Mean-center each rater's criterion scores (`raw - rater_mean + global_mean`) before averaging across raters.

2. **Unilateral `SAME` merges + `< 2 raters` rule breaks 3-member rooms (Gaming / Ranking)**
   *Flaw:* Any single member can bury a rival idea via `SAME: #mine = #rival`. Worse, merging real blind-Round-1 duplicates takes the `union of authors`: in a 3-member room, a 2-author merge leaves **1 eligible non-author rater** (a 3-author merge leaves 0), auto-disqualifying convergent ideas under `< 2 raters`. Even unmerged ideas fail if a single `SCORE` line is malformed.
   *Fix:* Require `>= 2` members (or target-author consent) to collapse `SAME`; otherwise pass it as an advisory note to synthesis. Set the rater floor to `max(1, min(2, room_size - len(authors)))`, allowing co-authors to rate unanimous 3-way duplicates.

3. **Byte-cap "keep newest" evicts Round 1 roots + brittle parsing and resume (Data / Cost / Resume)**
   *Flaw:* Keeping *newest* entries on byte-cap overflow evicts `#i1..#iK` (foundational Round 1 ideas and lowest-ID merge targets), so Converge raters cannot see or score them. Also, requiring a literal em-dash (`—`) drops lines using `-`, `--`, or `:`, and mid-round crashes during sequential Build turns can shift `#iN` IDs if state saves only per round [unverified how `dtv8` checkpoints turns].
   *Fix:* Never evict oldest ideas; cap per-idea length (~280 chars) and total `max_ideas` (e.g., 60). Accept `—`, `--`, `-`, or `:` delimiters. Persist the ledger append-only after **each member turn** (deterministic roster order in Round 1 [unverified]), store `authors` as a list, and resolve `SAME` chains via union-find to lowest ID.

## 3. Scope for v1: Cut vs. Missing

**Cut from v1:**
- **D8 `lang` ledger rendering:** Plain one-line rows are already compact and vendor-neutral (the draft's D8 example leaks a vendor name); defer D8 hooks [unverified how `lang` integrates with pinned blocks].
- **Inferring criteria from prose briefs:** Guessing criteria count from free text breaks the fixed 3-number score parser. Use default `value,feasibility,novelty` plus an explicit `--brainstorm-criteria` list.

**Missing for v1:**
- **Pro + risk in `SCORE` lines:** Criticism is banned before Round R, and `SCORE` takes one `<reason>`. Require `pro: ... | risk: ...` so popular top-5 ideas have member-sourced "reasons against" rather than moderator guesswork.
- **Anonymized live ledger:** Omit authors from `=== IDEAS ===` during Build and Converge (tell each member its own IDs to skip; strip self-scores in code) to prevent peer bias. Reveal authors in Synthesis and Result JSON.
- **Zero-parse retry + byte-identical test:** Retry once if a turn yields 0 valid lines, and add a regression test proving debate mode is byte-identical when `brainstorm: false`.

## 4. Final Verdict: **BUILD WITH CHANGES**

1. Add two-step Converge (`TOP` shortlist -> `SCORE` top 12) when live ideas `> 12`.
2. Mean-center per-rater scores to remove harsh-rater advantage.
3. Require 2-member confirmation for `SAME` merges and use dynamic `min_raters` for 3-member rooms.
4. Replace "keep newest" eviction with per-idea char caps + `max_ideas`; checkpoint per turn with union-find merges.
5. Use explicit `brainstorm_criteria` config, flexible delimiters, `pro | risk` in `SCORE`, and live author anonymization.
