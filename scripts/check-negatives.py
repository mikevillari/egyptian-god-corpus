#!/usr/bin/env python3
"""Re-test every searched-not-found disproof against sources it never saw.

The corpus audits positive claims heavily. An attestation gets a table row, a source
page, a link check, a duplicate check, and a stale-thread checker asking whether it is
still true. **A negative claim gets one sentence and nothing ever reads it again** — and
today that asymmetry produced five separate errors in one session:

  sepa          recorded a false positive; eight real hits and a sentence in BD XVII
  mehet-weret   "searched, not found" — 45 hits, with the variant printed on its own page
  wadj-wer      the same, four hits
  sopdu         "unresearched" while the archive named him 94 times
  aten          a thread saying "not archived" about pp. 74-79 of a volume it cited six times

The fix is structural rather than another sweep. **A negative result is only true of the
archive it was computed against**, and this corpus's disproofs say so out loud: each one
lists the sources searched and the date. That makes the claim re-executable — so when the
archive grows, every disproof that predates a source becomes *unverified*, and can be
re-run automatically against exactly the material it never saw.

That is what this does. It is the negative-space twin of check-stale-threads.py, which
asks the same question of positive claims (C388).

  UNVERIFIED   the disproof never saw source X. Says nothing about whether it is wrong.
  LEAD         a possible spelling occurs in a source the entry did not list.

    python3 scripts/check-negatives.py
    python3 scripts/check-negatives.py --verbose
"""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spell_variants import variants          # noqa: E402  (same rules, same self-test)

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources-texts"
ENTRIES = ROOT / "entries"

# Entries name sources by stem minus the scan-provenance suffix: the file is
# `budge-1895-book-of-the-dead-ani-ocr.txt` and the entry writes
# `budge-1895-book-of-the-dead-ani`. Compare on the normalised form or every source
# reads as uncovered.
SUFFIX = re.compile(r"-(ocr|english|alt-scan|fr|de|babbitt-loeb|macaulay|griffith)$")

# Short candidates collide with everything. The confirmed rescues were all longer than
# this (mehurt, uatchur, amentet, septu, kerhet, unnut), so the floor costs nothing.
MIN_LEN = 5


def norm(stem):
    # Some older notices drop -ocr but keep -fr. Normalise both records alike.
    while SUFFIX.search(stem):
        stem = SUFFIX.sub("", stem)
    return stem


def declared(text):
    """(date, {normalised source names}) a disproof says it searched."""
    m = re.search(r"searched on \*\*(\d{4}-\d{2}-\d{2})\*\*", text)
    if not m:
        return None, set()
    head = text.split("Terms tried")[0]
    return m.group(1), {norm(s) for s in re.findall(r"`([a-z0-9][a-z0-9.-]+)`", head)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verbose", "-v", action="store_true")
    ap.add_argument("--max-variants", type=int, default=60,
                    help="variants per name; the full set is slow across 200+ entries")
    a = ap.parse_args()

    files = sorted(SRC.glob("*.txt"))
    corpus = {norm(f.stem): re.sub(r"\s+", " ", f.read_text(errors="ignore")) for f in files}

    rows, unverified = [], Counter()
    checked = 0
    no_baseline = 0
    for p in sorted(ENTRIES.glob("*.md")):
        text = p.read_text()
        if "**Status:** ☐ stub" not in text[:500] or "searched-not-found" not in text[:500]:
            continue
        date, seen = declared(text)
        if not date:
            no_baseline += 1
            continue
        gaps = sorted(set(corpus) - seen)
        if not gaps:
            continue
        checked += 1
        for g in gaps:
            unverified[g] += 1

        slug = p.stem
        # Only the display name and its variants — the entry's own claimed method.
        cands = [v for v in variants(slug)[: a.max_variants] if len(v) >= MIN_LEN]
        for g in gaps:
            body = corpus[g]
            for v in cands:
                # Capitalisation reduces noise from common words but may miss
                # all-caps, lowercase or transliterated names. These are leads.
                term = v[0].upper() + v[1:]
                if term not in body:
                    continue
                n = len(re.findall(rf"\b{re.escape(term)}\b", body))
                if n:
                    rows.append((slug, g, v, n))
                    break

    print(f"{checked} search records omit at least one current text")
    print(f"{no_baseline} stubs lack a machine-readable search baseline")
    print(f"{len(files)} plain-text sources in the archive now\n")

    print("Search records missing each text:")
    for s, c in unverified.most_common():
        print(f"  {c:>4} records omit  {s}")

    print(f"\nLEADS — a candidate spelling occurs in a source missing from the search record  ({len(rows)})")
    if not rows:
        print("  none with the spellings and case tested.")
    for slug, src, v, n in sorted(rows, key=lambda r: -r[3])[: None if a.verbose else 40]:
        print(f"  {slug:24} {v:22} {n:>4} hit(s) in {src}")
    if not a.verbose and len(rows) > 40:
        print(f"  … and {len(rows) - 40} more (use --verbose)")

    print("\nA hit is a LEAD, not a god: several will be ordinary words or place names.")
    print("Read the passage before regrading anything (C393, C416, C462).")
    return 1 if rows else 0


if __name__ == "__main__":
    sys.exit(main())
