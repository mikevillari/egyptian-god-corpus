#!/usr/bin/env python3
"""Generate entry files that can be built from data alone.

Two jobs, both conservative:

1. **Named assessors** — individual ○ name-only entries for the assessors of
   BD 125 that Budge actually transliterates as names. Most of the list he
   renders as translated epithets ("thou whose strides are long"), which are
   not names and do not get entries; they live on the roster page instead.

2. **Census stubs** — a ☐ stub for every census name with no entry file yet.
   A stub carries the name, the source description, and nothing else. It
   contains **no synthesized prose**: it is a placeholder that records what is
   claimed and by whom, so the corpus is fully enumerated without being
   fabricated.

Hand-written entries are never touched: any file lacking the GENERATED marker
is left exactly as it is.

    python3 scripts/generate-entries.py [--stubs]
"""
import json
import re
import sys

import investigate
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTRIES = ROOT / "entries"
TODAY = date.today().isoformat()

GENERATED = "<!-- generated: do not hand-edit; see scripts/generate-entries.py -->"

# The standing notice required at the head of every Investigated claims section
# (ENTRY-FORMAT.md §3b). Reproduced verbatim; do not reword per entry.
NOTICE = """> **Working material — not established fact.** This section records claims and
> working hypotheses that have not yet been confirmed against a dated primary
> source or peer-reviewed scholarship. It is provided to show the current state
> of an open investigation, and it is expected to change: statements here may be
> revised, reattributed, or withdrawn entirely as research proceeds. Nothing in
> this section should be cited as established, and it carries none of the
> authority of the attested sections above. Where a claim is later confirmed, it
> moves out of this section and into the entry proper with its citation."""

# Assessor entries are now driven by the merged roster (data/assessors-merged.json),
# which carries the transliterated Egyptian names from Budge 1904 alongside the
# towns and sins from Budge 1901. Every assessor with a recovered name gets an
# entry; the one lost in the scan (number 16) does not.


def ordinal(n: int) -> str:
    if 10 <= n % 100 <= 20:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def slugify(name: str) -> str:
    s = name.lower()
    for a, b in [("ā", "a"), ("ē", "e"), ("ī", "i"), ("ō", "o"), ("ū", "u"),
                 ("ʿ", ""), ("ꜥ", ""), ("ꜣ", "")]:
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


# Second, independent guard. The GENERATED marker is the primary protection,
# but it is a marker *inside the file* — and an iCloud sync conflict once
# resurrected a stale generated stub on top of two researched entries (Hathor
# and Ptah, 2026-07-29). So also refuse to touch any slug that the data layer
# says has been researched, whatever the file happens to contain.
def _researched_slugs():
    f = ROOT / "data" / "entries.json"
    if not f.exists():
        return set()
    return {e["slug"] for e in json.loads(f.read_text())["entries"]
            if e.get("grade") not in (None, "stub")}


RESEARCHED = _researched_slugs()


def writable(path: Path) -> bool:
    """True only if this file is safe to overwrite with generated content."""
    if path.stem in RESEARCHED:
        return False                      # graded above stub — never regenerate
    if not path.exists():
        return True
    return GENERATED in path.read_text()


def gen_assessors() -> set:
    data = json.loads((ROOT / "data" / "assessors-merged.json").read_text())
    written = set()
    for r in data["assessors"]:
        name = r.get("name")
        if not name:
            continue
        slug = r["slug"]
        path = ENTRIES / f"{slug}.md"
        if not writable(path):
            print(f"  skip (hand-written): {slug}.md")
            continue

        num = r["number"]
        ord_label = ordinal(num)
        place = r.get("place")
        place_note = f" ({r['place_modern']})" if r.get("place_modern") else ""

        # What we can say depends on which sources cover this number.
        if place and r.get("declaration"):
            centre = f"**Cult centres:** {place}{place_note} — the place this assessor \"comes forth from\"\n"
            detail = (
                f"This one comes forth from {place}{place_note}, and the sin denied "
                f"before them is {r['sin_denied']}."
            )
            says = (
                f"In Budge's 1901 translation of the same papyrus, declaration "
                f"{num} runs:\n\n"
                f"> \"Hail, {r.get('epithet_translated', name)}, who comest forth from "
                f"{place}{place_note}, {r['declaration']}.\" [budge-1901]\n\n"
                f"Budge translates the address rather than transliterating it there; "
                f"the name **{name}** comes from his 1904 list of the assessors, drawn "
                f"from the same sheet of the same papyrus [budge-1904]."
            )
            rows = (
                f"| `[budge-1904]` | *Gods of the Egyptians* I, assessor list, no. {num} | the Egyptian name |\n"
                f"| `[budge-1901]` | BD 125, declaration {num} | the home town and the sin judged |"
            )
        else:
            centre = ""
            detail = (
                "The town this assessor comes forth from and the sin denied before "
                "them are not yet recovered: the 1901 anthology prints only the "
                "first twenty-five declarations, and this is not among them."
            )
            says = (
                f"The name **{name}** appears as number {num} in Budge's list of the "
                f"forty-two assessors, taken from the Papyrus of Nebseni "
                f"[budge-1904]. The corresponding declaration — the town and the "
                f"specific sin — awaits a complete public-domain witness to the "
                f"spell."
            )
            rows = (
                f"| `[budge-1904]` | *Gods of the Egyptians* I, assessor list, no. {num} | the Egyptian name and position in the roster |"
            )

        flags = []
        if r.get("ocr_corrected"):
            flags.append(
                "- The scan of the 1904 list damaged this name; the reading here is an "
                "OCR repair, recorded in `scripts/extract-assessor-names.py`. Confirm "
                "against the page image."
            )
        if r.get("budge_uncertain"):
            flags.append("- Budge himself marks this reading with a query.")
        flag_block = ("\n" + "\n".join(flags)) if flags else ""

        body = f"""{GENERATED}
# {name} — the {ord_label} assessor

**Status:** ○ name-only ({TODAY}) · **Badge:** New Kingdom · **Chips:** attested-name-only
**Domains:** judgment of the dead
{centre}**Related:** [the-assessors-of-maat](../pages/the-assessors-of-maat.md) · [maat](maat.md) · [osiris](osiris.md)

## Overview

One of the forty-two assessors who hear the Negative Confession in the hall of
the Two Truths. {detail}

That is the whole of the attested record: a name, a position in the roster, and
— where the text survives — a town and one sin. There is no myth, no cult, and
no independent iconography. The entry stays this length until a further
attestation is found.

## What the texts say

{says}

---

## Primary attestations

| Source | Locus | Attests |
|---|---|---|
{rows}

## Sources

- `[budge-1904]` — Budge, *The Gods of the Egyptians*, Vol. I (1904). Public domain. Budge caveat applies (`04-BIBLIOGRAPHY.md`); this is a transcribed name list, which is where he is most dependable.
- `[budge-1901]` — Budge, trans., *Egyptian Literature* (1901). Public domain.

## Open threads

- Compare against other witnesses (Papyrus of Ani, Papyrus of Nu, the Turin recension); assessor names and order vary between copies.
- Confirm whether this is an independent being or an epithet of a known god.{flag_block}

## Art notes

- No individual iconography attested. No character art. The roster diagram and the historical judgment vignette are the correct treatment.
"""
        path.write_text(body)
        written.add(slug)
    print(f"  assessor entries written: {len(written)}")
    return written


def gen_stubs(protected: set) -> int:
    census = json.loads((ROOT / "data" / "master-index.json").read_text())
    written = skipped = unchanged = 0
    for d in census["deities"]:
        slug = slugify(d["name"])
        if not slug:
            continue
        path = ENTRIES / f"{slug}.md"
        if slug in protected or not writable(path):
            skipped += 1
            continue

        claims = investigate.build_section(d["name"], d["description"] or "")
        claims_block = f"""
## Investigated claims

{NOTICE}

{claims}
""" if claims else ""

        body = f"""{GENERATED}
# {d['name']} — unresearched

**Status:** ☐ stub ({TODAY}) · **Chips:** unresearched
**Related:** [master index](../01-MASTER-INDEX.md)

## What is claimed

The census carries this name with the following description, taken verbatim
from the aggregate list it was extracted from:

> {d['description'] or '_no description in source_'}

Source grading in that list: **{d['section']} / {d['subsection']}**.

## Research status

**Not yet researched.** Nothing above has been checked against a primary text.
No claim on this page should be cited. The description is recorded so the
roster is complete and so the starting point is visible — not because it is
established.

Per `00-README.md` rule 4, an aggregate list is sufficient to show a name is in
circulation and never sufficient to show it is attested. This entry becomes a
real one when someone finds it in a primary source and fills in the format from
`ENTRY-FORMAT.md`.
{claims_block}
---

## Primary attestations

None checked.

## Sources

- `[wp-list-egyptian-deities]` — English Wikipedia, *List of Egyptian deities*, retrieved 2026-07-28. Aggregate list; census use only.

## Open threads

- Search the Amduat and Book of Gates rosters [budge-1905] for this name.
- Search the Book of the Dead spell list [budge-1901].
- Establish the Egyptological transliteration and the earliest attested period.
- Determine whether this is an independent deity or an epithet.
"""
        if path.exists() and path.read_text() == body:
            unchanged += 1
            continue
        path.write_text(body)
        written += 1
    print(f"  stubs written: {written}; unchanged: {unchanged}; "
          f"researched entries preserved: {skipped}")
    return written


def main():
    ENTRIES.mkdir(exist_ok=True)
    print("named assessors:")
    protected = gen_assessors()
    if "--stubs" in sys.argv:
        print("census stubs:")
        gen_stubs(protected)
    else:
        print("census stubs: skipped (pass --stubs to generate)")
    total = len(list(ENTRIES.glob("*.md")))
    print(f"\nentries/ now holds {total} files")


if __name__ == "__main__":
    main()
