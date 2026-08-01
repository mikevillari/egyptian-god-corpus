#!/usr/bin/env python3
"""Extract the twelve divisions of the Amduat and their named gods.

Source: E. A. Wallis Budge, *The Egyptian Heaven and Hell*, Vol. I — the Book
of Am-Tuat (1905), Internet Archive full text (`theegyptianheave01budgiala`).
Public domain.

**This extraction is OCR-derived.** The Archive's scan interleaves hieroglyphs
as garbled characters, and Budge's transliterations use diacritics the OCR
frequently drops or mangles. Every record therefore carries
`requires_verification: true`. Names extracted here are leads to be checked
against the page images — they are not yet attestations, and nothing from this
file may be promoted into an entry's `## Primary attestations` table until a
human has confirmed it against the plate.

    python3 scripts/extract-amduat.py <budge-vol1.txt>
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "amduat-hours.json"

ORDINALS = ["FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH",
            "SEVENTH", "EIGHTH", "NINTH", "TENTH", "ELEVENTH", "TWELFTH"]

DIVISION = re.compile(
    r"THE\s+(" + "|".join(ORDINALS) + r")\s+DIVISION\s+OF\s+THE\s+TUAT,?"
    r"(?:\s+WHICH\s+IS\s+CALLED\s+(?P<name>[A-Z][A-Z\-\. ]{1,45}?)[\.,])?",
    re.I,
)

# Budge names deities inline as "the god X" / "the goddess Y".
DEITY = re.compile(r"\bThe\s+(god|goddess)\s+([A-Z][A-Za-z]+(?:-[A-Za-z]+)*)")

# OCR artefacts that are certainly not names.
NOISE = {"Tuat", "Sun", "Boat", "Division", "Hour", "Chapter", "Book", "Am"}


def main():
    src = Path(sys.argv[1])
    text = re.sub(r"\s+", " ", src.read_text(errors="ignore"))

    # A division is mentioned several times — in the table of contents, in
    # cross-references, and at its own chapter heading. Prefer the occurrence
    # that carries "WHICH IS CALLED <name>" (the real heading); failing that,
    # take the last mention, since the contents list comes first.
    candidates = {}
    for m in DIVISION.finditer(text):
        key = m.group(1).upper()
        name = (m.group("name") or "").strip(" .")
        prev = candidates.get(key)
        if prev is None or (name and not prev[1]) or (bool(name) == bool(prev[1])):
            candidates[key] = (m.start(), name)

    marks = [(k, pos, name) for k, (pos, name) in candidates.items()]
    marks.sort(key=lambda x: x[1])

    divisions = []
    for i, (key, start, name) in enumerate(marks):
        end = marks[i + 1][1] if i + 1 < len(marks) else len(text)
        chunk = text[start:end]

        deities, dseen = [], set()
        for dm in DEITY.finditer(chunk):
            nm = dm.group(2)
            if nm in NOISE or len(nm) < 3 or nm.casefold() in dseen:
                continue
            dseen.add(nm.casefold())
            deities.append({"name": nm, "sex": dm.group(1)})

        divisions.append({
            "hour": ORDINALS.index(key) + 1,
            "ordinal": key.title(),
            "division_name": name or None,
            "division_name_ocr_suspect": bool(name and re.search(r"(II|IJ|EEU|RIJ)", name)),
            "named_deities": deities,
            "deity_count": len(deities),
        })

    missing = sorted(set(range(1, 13)) - {d["hour"] for d in divisions})

    payload = {
        "corpus": "Amduat (the Book of Am-Tuat) — the twelve divisions of the Tuat",
        "source": "budge-1905",
        "edition": "Budge, The Egyptian Heaven and Hell, Vol. I (1905)",
        "archive_id": "theegyptianheave01budgiala",
        "licence": "public domain",
        "extraction": "OCR full text, pattern-matched",
        "requires_verification": True,
        "verification_note": (
            "OCR-derived leads, not attestations. Budge's diacritics are "
            "frequently lost or mangled by the scan, and hieroglyph runs are "
            "interleaved as noise. Confirm each name against the page images "
            "before promoting it into any entry's Primary attestations table."
        ),
        "hours_missing_heading": missing,
        "divisions": divisions,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2))

    total = sum(d["deity_count"] for d in divisions)
    print(f"divisions found: {len(divisions)}/12   named-deity leads: {total}")
    for d in divisions:
        flag = " (OCR suspect)" if d["division_name_ocr_suspect"] else ""
        print(f"  hour {d['hour']:2d}  {str(d['division_name']):28s}{flag}  "
              f"{d['deity_count']} leads")
    if missing:
        print(f"  ! no heading matched for hour(s): {missing}")
    print(f"-> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
