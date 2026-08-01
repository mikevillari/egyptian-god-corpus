#!/usr/bin/env python3
"""Generate Budge-era spellings for a modern name and test them against the archive.

Three gods were recovered on one afternoon by guessing a spelling by hand:

    mehet-weret  ->  Meh-urt      45 hits, ● full, a major sky goddess
    wadj-wer     ->  Uatch-ur      4 hits, ◐ partial
    sopdu        ->  Sept         94 hits, ◐ partial

Each had been sitting in the unresearched residue, recorded as a name the shelf could
not reach. None of them was unreachable. The shelf is eighteen books published between
1882 and 1914, and the modern transliteration of Egyptian had not been invented yet —
so the census's `mehet-weret` and Budge's `Meh-urt` are the same six consonants written
by two conventions eighty years apart, and a literal search finds neither from the other.

Guessing works and does not scale. This applies the substitutions systematically.

The rules below are not general Egyptological transliteration. They are the specific
habits of THIS shelf, derived from pairs the corpus has already confirmed by reading the
passage — which is why `--selftest` exists and why it must keep passing: a rule set that
cannot rediscover the known rescues has no business proposing new ones.

    python3 scripts/spell-variants.py mehet-weret
    python3 scripts/spell-variants.py --all-stubs      # sweep every unresearched stub
    python3 scripts/spell-variants.py --selftest
"""
import argparse
import glob
import json
import re
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources-texts"

# Each rule is (modern, [Budge-era alternatives]). Applied to the whole string, so a name
# with two applicable rules yields the product of both.
RULES = [
    ("dj",  ["tch", "t", "d"]),      # djed -> tchet; djefa -> tchefa
    ("d",   ["d", "t"]),             # sopdu -> Septu
    ("kh",  ["kh", "x", "h"]),
    ("sh",  ["sh", "s"]),
    ("w",   ["u", "w"]),             # wadj -> uatch; wer -> ur
    ("aa",  ["aa", "a"]),
    ("ee",  ["e"]),
    ("y",   ["i", "y"]),
    ("i",   ["i", "a", "e"]),        # imentet -> Amentet
    ("o",   ["o", "e", "u", "a"]),   # sopdu -> Septu
    ("q",   ["q", "k"]),             # qerhet -> Kerhet
    ("j",   ["tch", "i"]),
    ("ph",  ["f", "p"]),
]

# Egyptian was written without vowels. The vowels in any transliteration are a modern
# convenience, and 1900-era editors supplied far fewer of them than current practice —
# so `weret` is Budge's `urt` and `mehet` is his `meh`. Substitution rules alone cannot
# reach those, because the difference is not one letter for another but a letter for
# nothing. Every candidate is therefore also emitted with its interior vowels stripped,
# singly and together. This is what took the self-test from 3/6 to passing.
VOWELS = "aeiou"


def _elisions(word):
    """The word with interior vowels dropped: one at a time, and all at once."""
    out = {word}
    idx = [i for i, c in enumerate(word) if c in VOWELS and 0 < i < len(word) - 1]
    for i in idx:
        out.add(word[:i] + word[i + 1:])
    if idx:
        out.add("".join(c for i, c in enumerate(word) if i not in set(idx)))
    # Also the common half-measure: drop every interior 'e' only.
    out.add(word[0] + re.sub(r"e", "", word[1:-1]) + word[-1] if len(word) > 2 else word)
    return {w for w in out if len(w) > 2}
# Endings drift independently of the stem: -et/-it/-t/-at are one another's variants, and
# a final -u is frequently dropped or added.
ENDINGS = [("et", ["et", "it", "t", "at", "ut"]),
           ("t",  ["t", "et", "it", "at"]),
           ("et", ["et", ""]),
           ("u",  ["u", "", "au"]),
           ("a",  ["a", "ah", ""])]


def _component_variants(stem, cap):
    """Every candidate spelling of ONE element of a compound name."""
    pieces, i = [], 0
    while i < len(stem):
        for src, alts in RULES:
            if stem.startswith(src, i):
                pieces.append(alts)
                i += len(src)
                break
        else:
            pieces.append([stem[i]])
            i += 1

    out = {stem}
    if pieces:
        total = 1
        for p in pieces:
            total *= len(p)
        if total <= cap * 8:
            for combo in product(*pieces):
                out.add("".join(combo))

    with_ends = set(out)
    for v in out:
        for suf, alts in ENDINGS:
            if v.endswith(suf):
                for a in alts:
                    with_ends.add(v[: -len(suf)] + a)

    elided = set(with_ends)
    for v in with_ends:
        elided |= _elisions(v)
    return {w for w in elided if w}


def variants(name, cap=400):
    """Budge-era candidate spellings for a modern slug.

    Compounds are expanded ELEMENT BY ELEMENT and then recombined. `mehet-weret` is
    Budge's `Meh-urt` only because *mehet* -> *meh* and *weret* -> *urt* independently;
    running the rules over the whole joined string cannot produce that, because the
    ending and elision rules only ever see the end of the last element. Getting this
    wrong is what kept the self-test at 5/6.
    """
    base = name.lower().replace("_", "-")
    parts = [p for p in base.split("-") if p]

    per_part = [_component_variants(p, cap) for p in parts]
    total = 1
    for s in per_part:
        total *= len(s)
    if total > cap * 40:          # very long compounds: vary one element at a time
        combos = set()
        for i, opts in enumerate(per_part):
            for alt in opts:
                combos.add(tuple(alt if j == i else parts[j]
                                 for j in range(len(parts))))
    else:
        combos = set(product(*per_part))

    final = set()
    for combo in combos:
        for joiner in ("-", "", " "):
            final.add(joiner.join(combo))
    # A compound may also be written as a single word and then re-elided across the seam.
    for v in list(final):
        if "-" not in v and " " not in v:
            final |= _elisions(v)
    return sorted(x for x in final if len(x) > 2)[:cap * 6]


def load_corpus():
    return {Path(p).name: re.sub(r"\s+", " ", Path(p).read_text(errors="ignore"))
            for p in sorted(glob.glob(str(SRC / "*.txt")))}


def probe(name, corpus, min_len=4):
    """(variant, hits) for each candidate that actually occurs, best first."""
    seen = {}
    for v in variants(name):
        if len(v) < min_len:
            continue
        n = sum(len(re.findall(rf"\b{re.escape(v)}\b", t, re.I)) for t in corpus.values())
        if n:
            seen[v] = n
    return sorted(seen.items(), key=lambda kv: -kv[1])


# Pairs confirmed by reading the passage, not by pattern-matching. If a rules change
# breaks any of these, the change is wrong.
KNOWN = [("mehet-weret", "mehurt"), ("wadj-wer", "uatchur"), ("imentet", "amentet"),
         ("sopdu", "septu"), ("qerhet", "kerhet"), ("unnit", "unnut")]


def selftest():
    ok = True
    for modern, budge in KNOWN:
        got = {v.replace("-", "").replace(" ", "") for v in variants(modern)}
        hit = budge in got
        print(f"  {'PASS' if hit else 'FAIL'}  {modern:14} -> {budge}")
        ok &= hit
    print("\nself-test " + ("passed" if ok else "FAILED — do not trust the sweep"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name", nargs="?")
    ap.add_argument("--all-stubs", action="store_true",
                    help="sweep every stub with no searched-not-found disproof")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--min-hits", type=int, default=3)
    a = ap.parse_args()

    if a.selftest:
        return selftest()

    corpus = load_corpus()

    if a.all_stubs:
        entries = json.loads((ROOT / "data" / "entries.json").read_text())["entries"]
        targets = [e for e in entries if e.get("grade") == "stub"
                   and "searched-not-found" not in (e.get("chips") or [])]
        print(f"sweeping {len(targets)} unresearched stubs against "
              f"{len(corpus)} sources\n")
        found = []
        for e in sorted(targets, key=lambda x: x["slug"]):
            hits = [(v, n) for v, n in probe(e["slug"], corpus) if n >= a.min_hits]
            # The slug itself matching is not a rescue — that is the search that already ran.
            hits = [(v, n) for v, n in hits
                    if v.replace("-", "") != e["slug"].replace("-", "")]
            if hits:
                found.append((e["slug"], hits[:4]))
        for slug, hits in sorted(found, key=lambda r: -r[1][0][1]):
            shown = ", ".join(f"{v} ({n})" for v, n in hits)
            print(f"  {slug:16} {shown}")
        print(f"\n{len(found)} of {len(targets)} stubs have a variant that hits "
              f"at >= {a.min_hits}.")
        print("A hit is a LEAD, not a god: read the passage before writing "
              "anything (C393, C416).")
        return 0

    if not a.name:
        ap.error("give a name, or --all-stubs, or --selftest")
    hits = probe(a.name, corpus)
    print(f"{len(variants(a.name))} candidate spellings for {a.name!r}; "
          f"{len(hits)} occur in the archive\n")
    for v, n in hits[:25]:
        print(f"  {v:24} {n:5} hit(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
