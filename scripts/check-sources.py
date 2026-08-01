#!/usr/bin/env python3
"""Verify every built /source/<key>/ page has a well-formed citation key.

The link checkers ask two questions: does every link have a target, and does every
page have an inbound link. Neither asks whether a page should have been built at all.

That gap hid C440 for several batches. A `neb-t-ankh` attestation row carried the cell
`[budge-1901v3]`, `[budge-1914]` — two keys where the builder expects one — so it minted
a source page named `budge-1901v3]`, `[budge-1914`, for a source that has never existed.
The site reported 0 broken and 0 orphaned throughout, because the entry linked to it.
**A link to a wrong page is still a link.**

The first version of this script tried to validate keys against the ones declared in
04-BIBLIOGRAPHY.md and reported 15 of 26 real sources as bogus: the bibliography names
works in its own namespace (`faulkner-1969`, `lgg`, `hornung`) and the entries cite in
another (`budge-1901v3`, `herodotus-bk2`). C391 applies — a checker whose first run is
mostly noise has a matching rule that was not thought through — so the rule was replaced
rather than tuned.

What actually distinguishes the phantom is **shape**. A citation key is a slug. The
phantom contained a bracket, a backtick, a comma and a space, because it was two keys
and a separator. Checking the shape is non-circular (it does not need a list of valid
sources, which is the thing that kept drifting) and it catches the whole class: any
attestation cell the builder failed to parse leaves punctuation in the directory name.

    python3 scripts/check-sources.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "site" / "dist.nosync" / "source"

# A citation key as the builder is entitled to receive it: lowercase slug, digits and
# dots allowed (`budge-1905-gates`, `budge-1901v3`, `plutarch-de-iside`). Anything with
# a bracket, backtick, comma or space in it is a parse failure wearing a directory name.
SLUG = re.compile(r"^[a-z0-9][a-z0-9.-]*$")


def main():
    if not DIST.exists():
        sys.exit("run site/build.py first")

    built = sorted(d.name for d in DIST.iterdir() if d.is_dir())
    malformed = [n for n in built if not SLUG.match(n)]

    for name in malformed:
        print(f"  MALFORMED  /source/{name}/")
        print("             not a slug — the builder was handed something it could not")
        print("             parse as one key. Look for an attestation table cell holding")
        print("             two citation keys, or stray punctuation inside the brackets.")

    print(f"\n{len(built)} source pages | {len(malformed)} malformed")
    if malformed:
        print("Fix the citation, rebuild, then remove the stale directory —")
        print("the builder does not clean dist between runs, so the page persists")
        print("and will keep reporting as orphaned until it is deleted.")
    else:
        print("clean")
    return 1 if malformed else 0


if __name__ == "__main__":
    sys.exit(main())
