#!/usr/bin/env python3
"""Extract the Assessors of Maat from the Negative Confession (BD 125).

Source: E. A. Wallis Budge's translation of the Papyrus of Nebseni
(British Museum No. 9,900, sheet 30), published in *Egyptian Literature*
(1901), transcribed on English Wikisource. Public domain.

The 1901 anthology prints items 1–25 only. Items 26–42 are NOT invented here —
they are left unextracted until a complete public-domain witness is sourced.
That gap is the point: see 00-README rule 4.

    python3 scripts/extract-assessors.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources-texts" / "budge-1901-bd125-negative-confession.txt"
OUT = ROOT / "data" / "assessors-of-maat.json"

# "Hail, <address>, who comest forth from <place>, I have not <sin>."
LINE = re.compile(
    r"^Hail,\s*(?P<address>.*?),\s*who\s+com(?:est|e)\s+forth\s+"
    r"(?:from|as)\s+(?P<place>.*?),\s*(?P<declaration>I\s+have\s+.*)$",
    re.S,
)


def clean(s: str) -> str:
    s = re.sub(r"\[\s*\d+\s*\]", "", s)      # footnote markers
    s = re.sub(r"[“”\"]", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip(" .,;")


def split_gloss(s: str):
    """Separate a trailing parenthetical gloss: 'Annu (Heliopolis)'."""
    m = re.match(r"^(.*?)\s*\((?:i\.e\.,\s*)?(.+?)\)\s*$", s, re.I)
    if m:
        return clean(m.group(1)), clean(m.group(2))
    return clean(s), None


def main():
    text = SRC.read_text()
    text = re.sub(r"\s*​\s*", " ", text)          # zero-width break marks
    text = text.replace("\n", " ")

    parts = re.split(r"(?<![0-9])(\d{1,2})\.\s*[“\"]", text)
    records = []
    for i in range(1, len(parts), 2):
        num = int(parts[i])
        body = parts[i + 1]
        body = re.split(r"\s*↑", body)[0]              # drop footnote block
        body = clean(body)

        m = LINE.match(body)
        if not m:
            print(f"  ! item {num} did not match; recorded raw")
            records.append({"number": num, "raw": body})
            continue

        address, address_gloss = split_gloss(m.group("address"))
        place, place_gloss = split_gloss(m.group("place"))
        declaration = clean(m.group("declaration"))
        sin = re.sub(r"^I have (?:not )?", "", declaration).strip(" .")

        records.append(
            {
                "number": num,
                "address": address,          # how the assessor is hailed
                "address_gloss": address_gloss,
                "place": place,              # the home town
                "place_modern": place_gloss,
                "declaration": declaration,  # verbatim, Budge 1901
                "sin_denied": sin,
                "source": "budge-1901",
                "witness": "Papyrus of Nebseni (BM 9,900, sheet 30)",
            }
        )

    payload = {
        "spell": "BD 125 — the Negative Confession",
        "translator": "E. A. Wallis Budge",
        "edition": "Egyptian Literature (1901)",
        "witness": "Papyrus of Nebseni, British Museum No. 9,900, sheet 30",
        "licence": "public domain",
        "extracted": len(records),
        "expected_total": 42,
        "gap_note": (
            "The 1901 anthology prints items 1-25 only. Items 26-42 await a "
            "complete public-domain witness; they are deliberately absent "
            "rather than reconstructed."
        ),
        "assessors": records,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2))
    print(f"extracted {len(records)} of 42 -> {OUT.relative_to(ROOT)}")
    for r in records[:3]:
        print(f"  {r['number']:2d}. {r.get('address','?')} — {r.get('place','?')} — "
              f"not {r.get('sin_denied','?')}")


if __name__ == "__main__":
    main()
