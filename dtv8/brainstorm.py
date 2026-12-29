"""Brainstorm mode, deterministic core (backlog 7, draft: debate/brainstorm-design-draft.md).

Everything here is plain code (no model calls): parse member turns into an idea ledger, merge duplicates, rank by
other members' scores, render the pinned block. The room wiring (prompts per phase, synthesis) waits for the
boss-trio design round. Generic: no member or vendor names.

Line forms (tolerant of bullets, numbering and **bold**; one item per line):
    IDEA: <title> — <text>                    new idea
    IDEA from #i3+#i7: <title> — <text>       idea that extends / combines others
    SAME: #i4 = #i9                           duplicate mark
    SCORE #i3: 4 3 5 — <reason>               one score per criterion, 1-5
    TOP: #i3, #i7, #i12                       the member's top picks
A line that starts like one of these but does not parse is counted in `malformed`, never guessed.
"""
from __future__ import annotations

import dataclasses
import re
import statistics

_PREFIX = r"^\s*(?:[-*+]\s+|\d+[.)]\s+)?(?:\*\*)?"
_IDEA = re.compile(_PREFIX + r"IDEA(?:\s+from\s+(?P<parents>#i\d+(?:\s*[+,&]\s*#i\d+)*))?\s*:?(?:\*\*)?\s*:?\s*"
                   r"(?P<title>[^—\n]+?)\s*(?:—|--| - )\s*(?P<text>.+?)\s*$", re.I)
_SAME = re.compile(_PREFIX + r"SAME\s*:?(?:\*\*)?\s*(?P<a>#i\d+)\s*=\s*(?P<b>#i\d+)\s*$", re.I)
_SCORE = re.compile(_PREFIX + r"SCORE\s+(?P<id>#i\d+)\s*:?(?:\*\*)?\s*(?P<nums>[1-5](?:[\s,/]+[1-5])*)\s*"
                    r"(?:(?:—|--| - )\s*(?P<reason>.*?))?\s*$", re.I)
_TOP = re.compile(_PREFIX + r"TOP\s*:?(?:\*\*)?\s*(?P<ids>#i\d+(?:\s*,\s*#i\d+)*)\s*$", re.I)
_STARTS = re.compile(_PREFIX + r"(IDEA|SAME|SCORE|TOP)\b", re.I)


@dataclasses.dataclass
class Idea:
    id: str
    title: str
    text: str
    author: str
    round: int
    parents: tuple[str, ...] = ()
    same_as: str | None = None                      # merged into this id
    authors: tuple[str, ...] = ()                   # union after duplicate merge
    scores: dict = dataclasses.field(default_factory=dict)       # rater -> [criterion values]
    reasons: dict = dataclasses.field(default_factory=dict)      # rater -> reason
    top_votes: int = 0


@dataclasses.dataclass
class Ledger:
    ideas: dict = dataclasses.field(default_factory=dict)        # id -> Idea (insertion order = id order)
    malformed: int = 0
    self_scores_ignored: int = 0

    def next_id(self) -> str:
        return f"#i{len(self.ideas) + 1}"

    def canonical(self, iid: str) -> str:
        seen = set()
        while iid in self.ideas and self.ideas[iid].same_as and iid not in seen:
            seen.add(iid)
            iid = self.ideas[iid].same_as
        return iid

    # -- parsing -----------------------------------------------------------------------------------------------
    def add_turn(self, author: str, round_no: int, text: str, *, max_new: int | None = None) -> list[str]:
        """Parse one member turn; returns the ids of new ideas. Scores on one's own ideas are ignored."""
        new: list[str] = []
        for line in (text or "").splitlines():
            if not _STARTS.match(line):
                continue
            m = _IDEA.match(line)
            if m:
                if max_new is not None and len(new) >= max_new:
                    continue
                parents = tuple(p for p in re.findall(r"#i\d+", m.group("parents") or "") if p in self.ideas)
                iid = self.next_id()
                self.ideas[iid] = Idea(iid, _clean(m.group("title")), _clean(m.group("text")), author, round_no,
                                       parents, authors=(author,))
                new.append(iid)
                continue
            m = _SAME.match(line)
            if m:
                self.mark_same(m.group("a"), m.group("b"))
                continue
            m = _SCORE.match(line)
            if m and m.group("id") in self.ideas:
                iid = self.canonical(m.group("id"))
                if author in self.ideas[iid].authors:
                    self.self_scores_ignored += 1
                    continue
                self.ideas[iid].scores[author] = [int(x) for x in re.findall(r"[1-5]", m.group("nums"))]
                if m.group("reason"):
                    self.ideas[iid].reasons[author] = _clean(m.group("reason"))
                continue
            m = _TOP.match(line)
            if m:
                for iid in dict.fromkeys(self.canonical(i) for i in re.findall(r"#i\d+", m.group("ids"))):
                    if iid in self.ideas and author not in self.ideas[iid].authors:
                        self.ideas[iid].top_votes += 1
                continue
            self.malformed += 1
        return new

    def mark_same(self, a: str, b: str) -> None:
        """Merge the higher id into the lower one (authors, parents, scores, votes)."""
        if a not in self.ideas or b not in self.ideas:
            self.malformed += 1
            return
        a, b = self.canonical(a), self.canonical(b)
        if a == b:
            return
        keep, gone = sorted((a, b), key=lambda i: int(i[2:]))
        k, g = self.ideas[keep], self.ideas[gone]
        g.same_as = keep
        k.authors = tuple(dict.fromkeys(k.authors + g.authors))
        k.parents = tuple(dict.fromkeys(k.parents + g.parents))
        for r, v in g.scores.items():
            if r not in k.authors:
                k.scores.setdefault(r, v)
        k.reasons = {**g.reasons, **k.reasons}
        k.top_votes += g.top_votes

    # -- ranking -----------------------------------------------------------------------------------------------
    def ranked(self, min_raters: int = 2) -> tuple[list[dict], list[dict]]:
        """(ranked, not_enough_ratings). Score = mean over raters of each rater's mean criterion value."""
        rows, thin = [], []
        for iid, it in self.ideas.items():
            if it.same_as:
                continue
            per_rater = [statistics.mean(v) for v in it.scores.values() if v]
            row = {"id": iid, "title": it.title, "text": it.text, "authors": list(it.authors),
                   "parents": list(it.parents), "raters": len(per_rater), "top_votes": it.top_votes,
                   "score": round(statistics.mean(per_rater), 3) if per_rater else None}
            (rows if len(per_rater) >= min_raters else thin).append(row)
        rows.sort(key=lambda r: (-r["score"], -r["top_votes"], int(r["id"][2:])))
        for n, r in enumerate(rows, 1):
            r["rank"] = n
        return rows, thin

    # -- prompt block ------------------------------------------------------------------------------------------
    def block(self, max_bytes: int = 4000) -> str:
        head = "=== IDEAS (brainstorm ledger; ids are stable, duplicates merged into the lower id) ==="
        lines = []
        for iid, it in self.ideas.items():
            if it.same_as:
                continue
            par = f" (from {'+'.join(it.parents)})" if it.parents else ""
            lines.append(f"{iid}{par} {it.title} — {it.text} [by {', '.join(it.authors)}]")
        dropped = 0
        while lines and len("\n".join([head, *lines]).encode()) > max_bytes:
            lines.pop(0)                             # oldest first: newest ideas stay visible
            dropped += 1
        if dropped:
            lines.insert(0, f"+{dropped} older ideas not shown (ids still valid).")
        return "\n".join([head, *lines]) if self.ideas else ""


def _clean(s: str) -> str:
    return " ".join((s or "").replace("**", "").split()).strip(" .")
