# Review: brainstorm mode draft

I have not checked the repo for this review. Anything that depends on current code is marked [unverified].

## 1. Open questions

**Q1: Scores or approval votes?** Use approval votes in v1. Each member names its top K (default 5) from ideas it did not author, with one short reason per pick: `TOP #i3: <reason>`.
- Votes are cheaper and simpler to parse.
- They avoid rater calibration: one member's "3" is another's "4".
- The reasons give the moderator its "for" material. "Against" comes from an optional `WEAK #i9: <reason>` line, which is reported but not ranked.
- Rank by votes divided by eligible voters (members who did not author the idea). Break ties by raw votes, then by id.
- Add per-criterion scores in v2 only if the study shows votes are too coarse.

**Q2: Cap on ideas?** Add a hard cap, `brainstorm_max_ideas`, default 30.
- Ideas past the cap are rejected by code, counted, and reported. They are not silently dropped.
- With approval votes, one converge step is enough, so there is no extra round and no two-step converge.

**Q3: Should the leader have a special role?** No, the leader is a normal member.
- Criteria come from the brief, or from the default list.
- A leader-written criteria step adds a turn and concentrates influence. The design exists to prevent that.

**Q4: Stay tool-light?** Confirmed: no web, no builds, no writes.
- File reads should stay at whatever debate mode allows by default [unverified: I have not checked the current default tool set].

**Q5: Measurement study?** The plan is good. Add three controls:
1. Match the token budget. The solo runs get the same total tokens as the team run, not the same number of turns.
2. Deduplicate the union of solo lists with the same SAME procedure, done by a blinded judge.
3. Record cost per accepted idea.

Also hide authorship and the source arm from the judges.

## 2. Top 3 risks, with fixes

**Risk 1: The ledger cap hides old ideas during voting (data and ranking).** "Newest kept when over the cap" means that in the converge round, members may not see the round-1 ideas. Those ideas are then under-rated for reasons that have nothing to do with quality. The fewer-than-2-raters rule then pushes them out entirely.
- Fix: in the converge round, render the full ledger in a compact form (id, title, and maybe the first ~80 characters).
- Together with the Q2 cap, the full ledger always fits. Add a test that the converge prompt contains every non-duplicate id.

**Risk 2: SAME lines can be gamed (gaming and ranking).** A member can mark a strong idea as `SAME` as its own weak, lower-id idea. Because duplicates merge into the lower id with a union of authors, that member gains co-authorship. A member can also bury a rival by merging it into an idea nobody likes.
- Fix: a SAME needs to be declared by a member who authored neither idea, or by 2 or more distinct members.
- Merge into the idea with more support, or into the lower id if neither has more. Keep the original authors as "authors", and list the merger only as "merged by".
- Report rejected SAME claims.

**Risk 3: Parsing drift and resume consistency.** Models vary in format: em dash, hyphen, colon, "#i3" vs "i3" vs "3", markdown tables, numbered lists. Your recent read-back fix (commit 0441711) shows this already happens.
- Fix for parsing:
  - Accept `—`, `-`, `:` as separators, and ids with or without `#` or `i`.
  - Put one exact example line in the prompt.
  - Ignore ids that are not in the ledger and count them per member.
  - If a member's malformed rate is over ~50%, flag that turn in the result.
- Fix for resume: rebuild the ledger on resume by re-parsing the stored turns, not only from the saved ledger snapshot. Ids are assigned in turn order, so the result is deterministic. Assert that the rebuilt ledger matches the snapshot, and warn if it does not [unverified: whether the raw turns are persisted in full today].

Smaller issues:
- Raw means with 2 raters vs 5 raters are not comparable. Approval-share with a minimum number of voters handles this.
- The example `by gemini` in a D8 row is fine as data, but the row must be rendered from the member's display id, never hardcoded.

## 3. Cut from v1 / missing from v1

**Cut:**
- Per-criterion 1-5 scores (see Q1).
- The D8 memory-line rendering of the ledger under `lang`. Use one plain block format first and add D8 later.
- The moderator's "ideas that merge well" section. It overlaps with the build rounds.

**Missing:**
1. **A byte-identical test for debate mode when brainstorm is off.** Use a golden transcript or prompt snapshot. This test should be the first one written.
2. **Edge cases:**
   - A member returns zero valid IDEA lines.
   - The ledger has fewer ideas than K.
   - Every member authored a given idea, so nobody is eligible to vote on it.
   - `--rounds 3` gives exactly one build round. Say that this is intended.
3. **A rule for how the build prompt states "no criticism".** Allowing one `RISK #iN: ...` line per turn may be worth it: it feeds the moderator's "against" section without derailing generation [unverified whether it helps; worth a pilot].
4. **The exact result JSON schema**, including `rejected_ideas_over_cap`, `rejected_same`, and the per-member malformed counts.
5. **Moderator guardrails.** The moderator can add a flag note but must not drop ideas from the top N. Code should check that the synthesis covers exactly the ranked ids in order.

## 4. Verdict

**BUILD WITH CHANGES:**
1. Approval votes (top K, non-own, with reasons) instead of 1-5 scores. Rank by vote share over eligible voters.
2. A hard idea cap (default 30). Reject and count ideas past it.
3. Show the full compact ledger in the converge round, never a truncated one.
4. SAME claims need a non-author or 2 members. Original authors stay authors.
5. Tolerant id and separator parsing, with per-member malformed counts.
6. On resume, rebuild the ledger from the stored turns and check it against the snapshot.
7. A golden test proving debate mode is byte-identical when brainstorm is off.
8. Code checks that the synthesis covers the ranked ids in order.
9. Defer to v2: per-criterion scores, D8 ledger rows, and the merge-suggestions section.

The core shape is sound and reuses existing parts: a blind diverge round, build rounds, a converge round, code-side ranking, and a moderator who cannot reorder the ranking.
