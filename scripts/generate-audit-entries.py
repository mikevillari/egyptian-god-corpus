#!/usr/bin/env python3
"""Write the ⚠ audit entries from data/audit-verdicts.json.

An audit entry is not a description of a god. It is a record of what was
checked, what was found, and what would settle the question — so that a reader
who meets the name elsewhere can see exactly what it rests on.

    python3 scripts/generate-audit-entries.py
"""
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTRIES = ROOT / "entries"
TODAY = date.today().isoformat()

GENERATED = "<!-- generated: do not hand-edit; see scripts/generate-audit-entries.py -->"

# Plain-English reading of each verdict, shown before the formal label. Same
# principle as the hour glance lines: the precise term stays, but never alone.
PLAIN = {
    "not-a-deity": "This is real — but it is not a god.",
    "epithet": "This is a nickname for a god we already have, not a separate one.",
    "plausible-pending-primary":
        "Probably genuine, but nobody has yet shown us an ancient text that names it.",
    "unsupported-pending":
        "We looked and found nothing. That is not proof it was invented — only that "
        "nothing we can check supports it.",
}

HEADLINE = {
    "not-a-deity": "not a deity",
    "epithet": "an epithet, not an independent deity",
    "plausible-pending-primary": "plausible, awaiting a primary source",
    "unsupported-pending": "unsupported by any check available",
}

CHIP = {
    "not-a-deity": "reclassified",
    "epithet": "epithet",
    "plausible-pending-primary": "suspected contamination",
    "unsupported-pending": "suspected contamination",
}


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def main():
    data = json.loads((ROOT / "data" / "audit-verdicts.json").read_text())
    limits = "\n".join(f"> {l}" for l in data["important_limits"])
    written = 0

    for v in data["verdicts"]:
        slug = slugify(v["name"])
        path = ENTRIES / f"{slug}.md"
        # Overwrite anything this pipeline generated (stubs included); never
        # touch a hand-written entry.
        if path.exists() and "<!-- generated:" not in path.read_text():
            print(f"  skip (hand-written): {slug}.md")
            continue

        body = f"""{GENERATED}
# {v['name']} — audit verdict

**Status:** ⚠ audit ({TODAY}) · **Verdict:** {HEADLINE[v['verdict']]} · **Chips:** {CHIP[v['verdict']]}
**Confidence:** {v['confidence']}
**Related:** [provenance audit](../data/provenance-audit.md) · [master index](../01-MASTER-INDEX.md)

## Why this entry exists

This name reached the census from an aggregate list whose only citation for it
was a source this reference does not accept — an excluded aggregator, a
self-published site, or in one case a student project. Rather than delete the
name or describe it as though it were established, the entry records the
investigation.

Deleting it would be tidier and less useful: a reader who encounters this name
elsewhere deserves to be able to find out what it actually rests on.

## What was checked

{chr(10).join('- ' + re.sub(r'^\\d+\\.\\s*', '', m) for m in data['method'])}

## What was found

{v['evidence']}

## Verdict — {HEADLINE[v['verdict']]}

**In plain English: {PLAIN[v['verdict']]}**

{v['consequence']}

**What would settle it:** {v['settles_it']}

## How much weight this carries

{limits}

---

## Primary attestations

None. That is the finding.

## Sources

- `[wp-list-egyptian-deities]` — English Wikipedia, *List of Egyptian deities*, retrieved 2026-07-28. Aggregate list; census use only, never sufficient to establish attestation.
- Excluded and not cited: the aggregator or self-published page that was this name's only support. See `04-BIBLIOGRAPHY.md`.
- `[lgg]` — Leitz (ed.), *Lexikon der ägyptischen Götter und Götterbezeichnungen*. In copyright and library-only; the reference most likely to settle these questions.

## Open threads

- {v['settles_it']}
- Re-run this audit once the Amduat and Book of Gates guardian rosters are recovered from better scans; several of these names may simply be residents of the underworld books.

## Art notes

- None. Audit entries get no art.
"""
        path.write_text(body)
        written += 1

    print(f"audit entries written: {written}")


if __name__ == "__main__":
    main()
