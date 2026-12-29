"""Thin adapter to the d8lang library (roadmap b2, backlog item 4). Generic: no member or vendor names.

`lang` is OFF by default, and off means byte-identical prompts (nothing here is called). When on:
- the shared prefix carries the D8 codebook (d8lang.system_prompt), once, in the cacheable part;
- team memory and fact-check findings are written as D8 memory lines BY CODE (no model call, always valid D8);
  the English stays in the database / findings rows for search, checkers and the human;
- transcript entries that carry a checked "d8" text (b3) are shown in D8, all others in English.
If d8lang cannot be imported, lang stays off and the doctor says why.
"""
from __future__ import annotations

try:
    import d8lang
    from d8lang import codebook as _cb, memory as _mem
except ImportError:          # pragma: no cover - exercised by test_lang via monkeypatch
    d8lang = None
    _cb = _mem = None

MEMORY_ACTS = {"fact": "claim", "decision": "choose", "lesson": "note"}


def available() -> bool:
    return d8lang is not None


def enabled(cfg: dict) -> bool:
    return bool(cfg.get("lang")) and available()


def version(cfg: dict) -> str:
    return str(cfg.get("lang_version") or _cb.DEFAULT)


def prefix(cfg: dict) -> str:
    """The codebook block for the shared prefix ('' when lang is off)."""
    return _cb.system_prompt(version(cfg)) if enabled(cfg) else ""


def memory_line(row: tuple, cfg: dict) -> str:
    """One team-memory row (memory.MemoryStore.retrieve column order) as a D8 memory line."""
    rid, kind, text, status, cite, how, _path, _sha, session = row[:9]
    return _mem.format_item(_mem.Item(
        id=f"#m{rid}", act=MEMORY_ACTS.get(kind, "note"), body=text, st=status if status in _cb.STATUSES else None,
        cite=tuple(str(cite).split()) if cite else (), how=how or None, src=session or None), version(cfg))


def finding_line(r: dict, cfg: dict, n: int = 0) -> str:
    """One fact-check finding as a D8 memory line."""
    st = str(r.get("status") or "").lower()
    rnd = r.get("round")
    return _mem.format_item(_mem.Item(
        id=f"#f{r.get('seq') if r.get('seq') is not None else n}", act="claim", body=str(r.get("claim") or ""),
        st=st if st in _cb.STATUSES else None, by=(str(r["raised_by"]),) if r.get("raised_by") else (),
        cite=tuple(str(r["cite"]).split()) if r.get("cite") else (), src=f"round {rnd}" if rnd is not None else None),
        version(cfg))
