"""Brainstorm core: parsing, duplicates, no self-scoring, ranking, block cap."""
import unittest

from dtv8.brainstorm import Ledger

R1_A = """Here are my ideas:
1. **IDEA:** Append-only log — write each change to a log and compact it nightly.
- IDEA: SQLite store — use an embedded database with WAL mode for durability.
IDEA: nothing here because no dash
"""
R1_B = """IDEA: Write-ahead log -- log first, apply later, replay on crash.
* IDEA: Sharded files — split keys by hash into 16 files."""
R2_A = """IDEA from #i1+#i4: Log with sharding — one append-only log per shard.
SAME: #i3 = #i1
TOP: #i5, #i2"""
R3_B = """SCORE #i1: 4 4 3 — simple and proven
SCORE #i2: 5, 4, 2 — robust but not novel
SCORE #i5: 3/3/5 - novel, more moving parts
SCORE #i4: 5 5 5 — my own idea
TOP: #i2, #i5"""
R3_C = """SCORE #i1: 4 5 3 — easy
SCORE #i2: 4 4 3
SCORE #i5: 4 3 4 — good fit
SCORE #i4: 2 3 3 — sharding alone does not fix durability
SCORE #i9: 5 5 5
TOP: #i1, #i5"""


class Brainstorm(unittest.TestCase):
    def ledger(self):
        L = Ledger()
        self.assertEqual(L.add_turn("alice", 1, R1_A), ["#i1", "#i2"])
        self.assertEqual(L.add_turn("bob", 1, R1_B), ["#i3", "#i4"])
        self.assertEqual(L.add_turn("alice", 2, R2_A), ["#i5"])
        L.add_turn("bob", 3, R3_B)
        L.add_turn("carol", 3, R3_C)
        return L

    def test_parse_forms(self):
        L = self.ledger()
        self.assertEqual(L.ideas["#i1"].title, "Append-only log")
        self.assertEqual(L.ideas["#i2"].text, "use an embedded database with WAL mode for durability")
        self.assertEqual(L.ideas["#i3"].title, "Write-ahead log")              # '--' separator
        self.assertEqual(L.ideas["#i5"].parents, ("#i1", "#i4"))
        self.assertEqual(L.malformed, 2)          # "no dash" IDEA line + SCORE on unknown #i9

    def test_duplicates_merge_into_lower_id(self):
        L = self.ledger()
        self.assertEqual(L.ideas["#i3"].same_as, "#i1")
        self.assertEqual(L.ideas["#i1"].authors, ("alice", "bob"))
        self.assertEqual(L.canonical("#i3"), "#i1")
        self.assertNotIn("Write-ahead log", L.block())

    def test_no_self_scoring_and_ranking(self):
        L = self.ledger()
        # bob co-authors #i1 after the merge and authored #i4: both of his scores on them are ignored
        self.assertEqual(L.self_scores_ignored, 2)
        ranked, thin = L.ranked(min_raters=2)
        ids = [r["id"] for r in ranked]
        self.assertEqual(ids, ["#i5", "#i2"])      # both 3.667 (11/3 from bob and carol); #i5 has 2 TOP votes, #i2 1
        self.assertEqual([r["id"] for r in thin], ["#i1", "#i4"])   # 1 rater each (carol)
        self.assertEqual(ranked[0]["rank"], 1)
        self.assertEqual(L.ideas["#i5"].top_votes, 2)   # bob + carol; alice's vote for her own idea is ignored
        self.assertEqual(ranked[0]["score"], 3.667)

    def test_top_votes_skip_own_ideas(self):
        L = Ledger()
        L.add_turn("alice", 1, "IDEA: A — a\nIDEA: B — b")
        L.add_turn("bob", 1, "IDEA: C — c")
        L.add_turn("alice", 2, "TOP: #i1, #i3")
        L.add_turn("bob", 2, "TOP: #i1, #i3, #i1")
        self.assertEqual(L.ideas["#i1"].top_votes, 1)          # alice's own vote ignored; bob's duplicate once
        self.assertEqual(L.ideas["#i3"].top_votes, 1)

    def test_block_cap_keeps_newest(self):
        L = Ledger()
        for i in range(60):
            L.add_turn("m", 1, f"IDEA: idea {i} — text {i} " + "x" * 40)
        b = L.block(max_bytes=1200)
        self.assertLessEqual(len(b.encode()), 1300)
        self.assertIn("idea 59", b)
        self.assertIn("older ideas not shown", b)

    def test_max_new_per_turn(self):
        L = Ledger()
        self.assertEqual(len(L.add_turn("m", 1, "\n".join(f"IDEA: t{i} — x" for i in range(9)), max_new=5)), 5)


if __name__ == "__main__":
    unittest.main()
