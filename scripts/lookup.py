#!/usr/bin/env python3
"""Search every archived source text for a name and show its context.

The workhorse for the audit pass and for triaging index candidates. Instead of
asking whether a name "sounds real", this asks the only question that matters:
**does it appear in a text we hold, and what does that text say about it?**

Matching is deliberately loose — OCR mangles diacritics and hyphens — so hits
are ranked by how exactly they match.

    python3 scripts/lookup.py Aby
    python3 scripts/lookup.py --json Fetket Denwen
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXTS = ROOT / "sources-texts"

CONTEXT = 220

_cache = {}


def load_texts():
    if not _cache:
        for p in sorted(TEXTS.glob("*.txt")) + sorted(TEXTS.glob("*.md")):
            _cache[p.name] = re.sub(r"\s+", " ", p.read_text(errors="ignore"))
    return _cache


# Egyptian was written without vowels, and every vocalised spelling in English
# is a convention. Modern Egyptological spellings and Budge-era ones therefore
# differ systematically for the same god: Kemwer/Kem-ur, Sedjem/Setem,
# Djehuty/Tehuti. Comparing consonantal skeletons is the appropriate test —
# it is how the language actually distinguishes words.
SKELETON_MAP = [
    (r"tch|dj|dz", "d"),
    (r"kh|gh", "h"),
    (r"sh", "s"),
    (r"ph", "f"),
    (r"th", "t"),
    (r"[wu]", "w"),
    (r"[iyj]", "y"),
    (r"[qkc]", "k"),
    (r"[sz]", "s"),
    (r"[^a-z]", ""),
]


def skeleton(name: str) -> str:
    s = name.lower()
    for pattern, repl in SKELETON_MAP:
        s = re.sub(pattern, repl, s)
    s = re.sub(r"[aeo]", "", s)          # drop the conventional vowels
    return re.sub(r"(.)\1+", r"\1", s)   # collapse doubled consonants


def variants(name: str):
    """OCR-tolerant patterns for a name, most exact first."""
    base = name.strip()
    if not base:
        return []
    exact = re.escape(base)
    loose = r"[\s.-]*".join(re.escape(t) for t in re.split(r"[\s.-]+", base) if t)
    patterns = [(r"\b" + exact + r"\b", "exact")]
    if loose and loose != exact:
        patterns.append((r"\b" + loose + r"\b", "loose (hyphen/space tolerant)"))
    # Edition-specific readings. A match still needs its surrounding words:
    # Mercer's ’iȝ.t occurs in two very different settings (§§131 and 1537).
    alias = {"iat": "iȝ.t", "sopdet": "Sothis", "sah": "Śȝḥ"}.get(base.casefold())
    if alias:
        patterns.append((r"\b" + re.escape(alias) + r"\b", "edition spelling"))
    return patterns


def search_skeleton(name: str, limit: int = 4):
    """Find words in the corpus sharing this name's consonantal skeleton."""
    target = skeleton(name)
    if len(target) < 3:                  # too short to be meaningful
        return []
    hits, seen = [], set()
    for fname, text in load_texts().items():
        for m in re.finditer(r"\b[A-Z][A-Za-z]*(?:[-\.][A-Za-z]+)*\b", text):
            word = m.group(0)
            if word.casefold() == name.casefold() or skeleton(word) != target:
                continue
            key = (fname, word.casefold())
            if key in seen:
                continue
            seen.add(key)
            a = max(0, m.start() - CONTEXT)
            hits.append({
                "source": fname,
                "match_kind": "skeleton (consonantal match)",
                "matched": word,
                "context": text[a:m.end() + CONTEXT].strip(),
            })
            if len(hits) >= limit:
                return hits
    return hits


def search(name: str, limit: int = 4):
    hits = []
    seen = set()
    for pattern, kind in variants(name):
        rx = re.compile(pattern, re.I)
        for fname, text in load_texts().items():
            for m in rx.finditer(text):
                key = (fname, m.start() // 200)
                if key in seen:
                    continue
                seen.add(key)
                a = max(0, m.start() - CONTEXT)
                hits.append({
                    "source": fname,
                    "match_kind": kind,
                    "matched": m.group(0),
                    "context": text[a:m.end() + CONTEXT].strip(),
                })
                if len(hits) >= limit * 4:
                    break
    if not hits:
        hits = search_skeleton(name, limit)
    order = {"exact": 0, "loose (hyphen/space tolerant)": 1, "edition spelling": -1}
    hits.sort(key=lambda h: order.get(h["match_kind"], 2))
    return hits[:limit]


def main():
    args = [a for a in sys.argv[1:] if a != "--json"]
    as_json = "--json" in sys.argv
    if not args:
        sys.exit(__doc__)

    results = {n: search(n) for n in args}

    if as_json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return

    for name, hits in results.items():
        print(f"\n{'=' * 70}\n{name}  —  {len(hits)} hit(s)\n{'=' * 70}")
        if not hits:
            print("  NO OCCURRENCE in any archived source text.")
            continue
        for h in hits:
            print(f"\n  [{h['match_kind']}] {h['source']}  (matched '{h['matched']}')")
            print(f"  …{h['context']}…")


if __name__ == "__main__":
    main()
