I'll read the global rules and the draft, then check how debate mode currently works so the review stays grounded in the actual room.

The draft is in. Next I’ll check how debate rounds, findings, and resume already work, and skip the other reviewers’ answers.

**Reviewer: Grok.** Design round on `debate/brainstorm-design-draft.md`. I also checked current debate round-1, findings, and `--resume` so the notes match the room as it runs today.

## 1. Open questions

**1. Scores or top-3 votes?** Use both, in two steps. Top-3 votes on the full ledger are cheap and hard to fake at scale. Then score only a shortlist (1–5 per criterion). Scores on every idea cost too many tokens and members will skip lines. Votes alone hide *why* an idea ranked high.

**2. Cap on ideas?** Yes. Converge in two steps: TOP votes first, then score the top 12. Also hard-cap the ledger (for example 24 live ideas). With 5 members the draft can pass 50 ideas; scoring all of them is the expensive path, and a 4000-byte pinned block cannot show them all.

**3. Leader role?** The leader is a normal member. Criteria come from the brief. If the brief names none, use the three defaults. A leader who writes criteria first steers the room.

**4. Tool-light?** Yes. Brainstorm stays read-only: no web search, no tests, no `--build` / `--verify`. Those stay in the Researcher project. `--brainstorm` with `--build` should be a hard CLI error.

**5. Measurement?** Yes, as a later study, not a v1 gate. Compare team vs union of single-model lists on count, duplicate rate, and blinded ratings of the top 5. Also record parse success, cost, and whether the code rank matches the judge. Duplicate rate from `SAME:` lines is a weak distinctness measure. [unverified] whether a blinded human judge is available for the first study.

## 2. Top 3 risks

**1. Parsing drops real ideas.** The draft accepts only line-anchored `IDEA:` / `SCORE` / `TOP` forms and ignores the rest. Members often write numbered prose, skip the dash, or put two ideas on one line. A silent ignore can empty the ledger.  
**Fix:** Put one strict form in the prompt. Count malformed lines. If a turn yields zero parsed ideas in diverge/build, or zero scores in converge, retry that member once with a short “use the line forms” note. Never guess a missing field. Require exactly N numbers on each `SCORE` line, matching the criterion list.

**2. One `SAME:` mark can rewrite the ranking.** The draft lets any member merge two ids. Merge goes to the lower id and unions authors, so a member can fold a rival idea into their own, or collapse two distinct ideas. After a merge, co-authors also lose the right to score that idea. Skipping scores is a second lever: ideas with fewer than 2 raters leave the ranked list.  
**Fix:** Treat `SAME:` as a proposal. Merge only when two different members mark the same pair (or when titles match after a simple normalize). Keep a `duplicates_proposed` list in the JSON. Set `min_raters` to `min(2, members − authors)` so a 3-member room can still rank. Ban self-votes on `TOP` as well as on `SCORE`.

**3. Cost and the pinned block hide the best early ideas.** Scoring 50 ideas is costly. The draft’s byte cap keeps the *newest* ideas, so round-1 ideas — the blind ones — drop out of later prompts. Sequential build rounds also let later speakers copy earlier ones.  
**Fix:** Cap live ideas. Pin round-1 ideas first, then later ones, and list hidden ids. Run build rounds in parallel and blind, same as diverge, so order does not decide who gets combined. Persist the ledger in `state.json`. On `--resume`, rebuild from stored turns and ignore a second ingest of the same turn.

A related round-1 issue: debate today is only partly blind. Critics answer in parallel; the leader speaks last and sees their ideas (`blind_first` also needs more than 2 members). Copying that path would anchor the leader. Diverge must be fully blind for every member.

## 3. Cut from v1 / what v1 still needs

**Cut:** D8 ledger rows; moderator “this ranking looks wrong” note; more than one build round (`--rounds 3` is enough); “which ideas merge well” in the synthesis; the measurement harness.

**v1 needs:**
- Off by default; debate prompts and result bytes unchanged when off (same check `lang` already uses).
- `--brainstorm` requires `--rounds >= 3`; refuse `--build`, `--verify`, `--test`.
- Force read-only turns even if `hands_on` is true.
- Ledger in resume state; new result fields beside the existing JSON, so old parsers still work.
- Criteria list fixed for the run and printed in the pinned block.
- Synthesis uses the code’s order and quotes SCORE reasons; it does not reorder.

## 4. Verdict

**BUILD WITH CHANGES**

1. Fully blind diverge and build rounds, including the leader.  
2. Two-step converge: TOP on all, scores on top 12; hard cap on live ideas.  
3. `SAME:` merges only with two independent marks.  
4. Exact criterion count; one retry on empty parse; adaptive `min_raters`.  
5. Pin round-1 ideas first under the byte cap.  
6. Leader is a normal member; criteria from the brief.  
7. Read-only, no build; ledger on resume; debate byte-identical when off.  
8. Cut D8 rows, extra build rounds, and the ranking-wrong note from v1.

The diverge → build → converge shape is the right one. The ranking must stay in code, and the parse/merge/cap rules need to be tight before this goes to main.
