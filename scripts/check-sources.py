#!/usr/bin/env python3
"""Verify every built /source/<key>/ page has a well-formed citation key.

The link checkers ask two questions: does every link have a target, and does every
page have an inbound link. Neither asks whether a page should have been built at all.

That gap hid C440 for several batches. A `neb-t-ankh` attestation row carried the cell
`[budge-1901v3]`, `[budge-1914]` — two keys where the builder expects one — so it minted
a source page named `budge-1901v3]`, `[budge-1914`, for a source that has never existed.
The site reported 0 broken and 0 orphaned throughout, because the entry linked to it.
**A link to a wrong page is still a link.**

Also verify the entry behind each page. Full, partial and name-only records
need at least one attestation. Each row must identify a single declared source,
a locus and a claim. A key is registered in 04-BIBLIOGRAPHY.md as [key] and
must have a corresponding source bullet in the entry. These are structural
checks only. They cannot tell whether an author interpreted a text correctly.

    python3 scripts/check-sources.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "site" / "dist.nosync" / "source"

# A citation key as the builder is entitled to receive it: lowercase slug, digits and
# dots allowed (`budge-1905-gates`, `budge-1901v3`, `plutarch-de-iside`). Anything with
# a bracket, backtick, comma or space in it is a parse failure wearing a directory name.
SLUG = re.compile(r"^[a-z0-9][a-z0-9.-]*$")


def check_evidence(entries, bibliography):
    errors, cited = [], set()
    for entry in entries:
        slug = entry["slug"]
        rows = entry.get("attestations", [])
        if entry.get("grade") in {"full", "partial", "name-only"} and not rows:
            errors.append(f"{slug}: {entry['grade']} without an attestation")
        sources = set(re.findall(r"\[([a-z0-9.-]+)\]", "\n".join(entry.get("sources", []))))
        for row in rows:
            key = row["source"].strip("[]")
            if not SLUG.fullmatch(key) or row["source"] != f"[{key}]":
                errors.append(f"{slug}: malformed source {row['source']}")
                continue
            cited.add(key)
            if not row["locus"].strip() or not row["attests"].strip():
                errors.append(f"{slug}: incomplete row for {key}")
            if key not in sources:
                errors.append(f"{slug}: missing source bullet for {key}")
            if f"[{key}]" not in bibliography:
                errors.append(f"{slug}: missing bibliography entry for {key}")
    return cited, errors


def main():
    if not DIST.exists():
        sys.exit("run site/build.py first")

    built = sorted(d.name for d in DIST.iterdir() if d.is_dir())
    malformed = [n for n in built if not SLUG.match(n)]

    entries = json.loads((ROOT / "data/entries.json").read_text())["entries"]
    cited, errors = check_evidence(entries, (ROOT / "04-BIBLIOGRAPHY.md").read_text())
    errors.extend(f"Missing source page: {key}" for key in sorted(cited - set(built)))
    errors.extend(f"Stale source page: {key}" for key in sorted(set(built) - cited))
    for error in errors:
        print(f"  {error}")

    for name in malformed:
        print(f"  MALFORMED  /source/{name}/")
        print("             not a slug — the builder was handed something it could not")
        print("             parse as one key. Look for an attestation table cell holding")
        print("             two citation keys, or stray punctuation inside the brackets.")

    print(f"\n{len(built)} source pages | {len(malformed)} malformed")
    rows = sum(len(e.get("attestations", [])) for e in entries)
    print(f"{len(entries)} entries | {rows} attestation rows | {len(errors)} evidence issues")
    if malformed:
        print("Fix the citation, rebuild, then remove the stale directory —")
        print("the builder does not clean dist between runs, so the page persists")
        print("and will keep reporting as orphaned until it is deleted.")
    if not (malformed or errors):
        print("clean")
    return 1 if malformed or errors else 0


if __name__ == "__main__":
    sys.exit(main())
