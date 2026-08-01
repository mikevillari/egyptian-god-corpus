#!/usr/bin/env python3
"""Check every census name against every roster extracted so far.

This is the payoff step for roster work. A census name that turns up in a dated
primary roster stops being an unsourced list entry and becomes an attested one —
and, just as usefully, we learn *what kind of thing* it is: a member of a bench,
a gate, an hour.

Rosters checked:
  - the 42 Assessors of Maat        (data/assessors-merged.json)
  - the 12 divisions of the Amduat  (data/amduat-hours.json)      — OCR leads
  - the 12 gates of the Book of Gates (data/book-of-gates.json)   — OCR leads

Confidence is reported honestly per roster: the assessor roster is a clean
print extraction, the other two are OCR leads that still need plate checks.

    python3 scripts/crossmatch.py
"""
import json
import re
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "roster-crossmatch.md"


def slugify(name: str) -> str:
    s = name.lower()
    for a, b in [("ā", "a"), ("ē", "e"), ("ī", "i"), ("ō", "o"), ("ū", "u")]:
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def load(path):
    p = ROOT / "data" / path
    return json.loads(p.read_text()) if p.exists() else None


def main():
    census = load("master-index.json")["deities"]
    by_slug = {}
    for d in census:
        by_slug.setdefault(slugify(d["name"]), d)

    hits = defaultdict(list)

    # 1. Assessors — clean print extraction, high confidence.
    merged = load("assessors-merged.json")
    if merged:
        for r in merged["assessors"]:
            if r.get("slug") and r["slug"] in by_slug:
                hits[r["slug"]].append({
                    "roster": "Assessors of Maat",
                    "position": f"no. {r['number']} of 42",
                    "source": "[budge-1904] / [budge-1901]",
                    "confidence": "high — clean print extraction, cross-validated",
                })

    # 2. Amduat — OCR leads.
    amduat = load("amduat-hours.json")
    if amduat:
        for div in amduat["divisions"]:
            for d in div["named_deities"]:
                s = slugify(d["name"])
                if s in by_slug:
                    hits[s].append({
                        "roster": "Amduat",
                        "position": f"hour {div['hour']}"
                                    + (f" ({div['division_name']})" if div.get("division_name") else ""),
                        "source": "[budge-1905]",
                        "confidence": "lead only — OCR, needs plate check",
                    })

    # 3. Book of Gates — OCR leads.
    gates = load("book-of-gates.json")
    if gates:
        names = [(g["gate_name"], f"gate of division {g['division']}") for g in gates["gates"]]
        names += [(n, "gate, division not recovered") for n in gates["unplaced_gate_names"]]
        for name, pos in names:
            s = slugify(name)
            if s in by_slug:
                hits[s].append({
                    "roster": "Book of Gates",
                    "position": pos,
                    "source": "[budge-1905b]",
                    "confidence": "lead only — OCR, needs plate check",
                })

    high = {s: v for s, v in hits.items() if any(h["confidence"].startswith("high") for h in v)}
    leads = {s: v for s, v in hits.items() if s not in high}

    lines = [
        "# Roster cross-match — census names found in primary rosters",
        "",
        f"Generated {date.today().isoformat()} by `scripts/crossmatch.py`.",
        "",
        "Every census name checked against every roster extracted so far. A hit "
        "means the name is not a free-floating entry on an aggregate list — it "
        "belongs to a known group in a dated text.",
        "",
        f"**{len(hits)} of {len(by_slug)} census names matched.**",
        "",
        "## Confirmed — clean extraction",
        "",
        "These carry a dated primary attestation and their entries have been "
        "rewritten accordingly.",
        "",
        "| Census name | Roster | Position | Source |",
        "|---|---|---|---|",
    ]
    for s in sorted(high):
        for h in high[s]:
            if h["confidence"].startswith("high"):
                lines.append(f"| {by_slug[s]['name']} | {h['roster']} | {h['position']} | `{h['source']}` |")

    lines += [
        "",
        "## Leads — OCR, not yet attestations",
        "",
        "These come from OCR extractions that carry `requires_verification`. "
        "They are recorded in the relevant entries' **Investigated claims** "
        "sections and must be confirmed against the page images before any "
        "entry's grade changes.",
        "",
        "| Census name | Roster | Position | Source |",
        "|---|---|---|---|",
    ]
    for s in sorted(leads):
        for h in leads[s]:
            lines.append(f"| {by_slug[s]['name']} | {h['roster']} | {h['position']} | `{h['source']}` |")

    lines += [
        "",
        "## What this tells us about the census",
        "",
        "Matches so far are dominated by the Assessors, which is expected: it is "
        "the only roster extracted from clean print. The Amduat and Book of "
        "Gates between them name several hundred more beings, and those rosters "
        "are currently only partially recovered. **The match rate should be "
        "expected to rise substantially once those are extracted from better "
        "scans** — which is the strongest argument for prioritising plate work "
        "over writing more prose.",
    ]

    OUT.write_text("\n".join(lines) + "\n")
    print(f"matched {len(hits)} census names ({len(high)} confirmed, {len(leads)} leads)")
    for s in sorted(high):
        print(f"  CONFIRMED  {by_slug[s]['name']:20s} {high[s][0]['roster']} {high[s][0]['position']}")
    for s in sorted(leads):
        print(f"  lead       {by_slug[s]['name']:20s} {leads[s][0]['roster']} {leads[s][0]['position']}")
    print(f"-> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
