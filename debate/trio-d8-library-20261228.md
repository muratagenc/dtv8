# D8 as its own project: boss trio 2026-12-28 00:06-00:08
## Grok
I'll read the owner's house rules and the D8/dtv8 design context so the boss-team answer is grounded in what's actually planned.

**Agree**, with four changes.

Keep everything as-is now. D8 is still design plus backlog, and b0.1 is running.

Shape: D8 lives as a library at `~/swhouse/libs/d8` (own MIT public repo, pip package), same pattern as `claude_cli`. House rule: projects never depend on each other, so dtv8 imports a lib. Keep it out of sharedlib.

Create the lib only if the b0.5 gate passes. Then b1 is born in d8: codec, codebook version+hash, tokenizer-cost, memory forms. dtv8 keeps a thin adapter (lang flag, render, English fallback). Gate fail: skip the lib and skip lang.py.

Changes:
1. Public d8 fixtures stay generic and anonymized. The 20 dtv8 turns stay private; live paired runs stay in dtv8.
2. Codec API takes a caller-supplied ledger. Room, member, and vendor names stay out.
3. English decode is part of the d8 contract, stored alongside d8.
4. Check the pip name; `d8` may already be taken.
## Gemini
**Agree** with Claude’s core plan: keep everything as-is while `b0.1` runs, house D8 at `~/swhouse/libs/d8` (satisfying both the owner’s standalone MIT framework goal and the house rule that projects only share via `libs`), and gate creation on `b0.5`.

**What to change:**
1. **Keep core schema-agnostic:** Don’t hardcode dtv8 `memory-item` forms in `libs/d8`. Ship generic typed schemas plus dual `(d8, en)` envelopes; let callers register domain forms (with optional presets).
2. **Add framework integration primitives (zero LLM deps):** Include a codebook system-prompt renderer (so any agent team can teach models D8 consistently) and structured parse errors for repair or English fallback.
3. **Multi-tokenizer benchmark:** Dense symbols can fragment across BPEs. Score the cost tool and `b0.5` benchmark across Claude, Gemini, and OpenAI tokenizers against terse English, not a single tokenizer.
4. **Create after `brainstorm`:** Run `b0.5` in dtv8’s eval harness first; initialize `~/swhouse/libs/d8` only after `b0.5` passes and `brainstorm` stabilizes the grammar, then move the 20-turn benchmark into `libs/d8`.
5. **Package name:** Publish on PyPI as `d8-lang` (keep `import d8`) to avoid `d8` naming collisions.
