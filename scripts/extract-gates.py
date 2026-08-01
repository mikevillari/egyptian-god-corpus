#!/usr/bin/env python3
"""Extract the gates of the Book of Gates and their divisions of the Tuat.

Source: E. A. Wallis Budge, *The Egyptian Heaven and Hell*, Vol. II — the Short
Form of the Book Am-Tuat and the Book of Gates (1905). Public domain. Internet
Archive: `egyptianheavenhe0002budg`.

**Scope note.** This scan is markedly worse than the Vol. I scan: hieroglyph
runs are interleaved as dense noise and many pages are barely recoverable. So
this extractor deliberately takes only the **structural** data — the named gates
and the divisions they open onto — which appears in chapter headings set in
clean capitals and survives the OCR intact.

It does **not** attempt to pull deity names from the body text. At this scan
quality that would produce a list of plausible-looking garbage, which is worse
than nothing. The per-gate guardian rosters need the page images.

    python3 scripts/extract-gates.py <heaven-and-hell-vol2.txt>
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "book-of-gates.json"

ORDINALS = ["FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH",
            "SEVENTH", "EIGHTH", "NINTH", "TENTH", "ELEVENTH", "TWELFTH"]

# "THE GATE OF SAA-SET. THE SECOND DIVISION OF THE TUAT."
PAIRED = re.compile(
    r"THE\s+GATE\s+OF\s+(?P<gate>[A-Z][A-Z\-\s]{2,30}?)\s*[\.,]\s*"
    r"THE\s+(?P<ord>" + "|".join(ORDINALS) + r")\s+DIVISION\s+OF\s+THE\s+TUAT",
    re.I,
)
GATE_ONLY = re.compile(r"THE\s+GATE\s+OF\s+([A-Z][A-Z\-\s]{2,30}?)\s*[\.,]")


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip(" .,-").title()


def main():
    text = re.sub(r"\s+", " ", Path(sys.argv[1]).read_text(errors="ignore"))

    gates = {}
    for m in PAIRED.finditer(text):
        hour = ORDINALS.index(m.group("ord").upper()) + 1
        gates.setdefault(hour, clean(m.group("gate")))

    # Gate names that appear without a division heading nearby.
    unpaired = []
    for m in GATE_ONLY.finditer(text):
        name = clean(m.group(1))
        if name and name not in gates.values() and name not in unpaired:
            unpaired.append(name)

    payload = {
        "corpus": "The Book of Gates — the twelve gates of the Tuat",
        "source": "budge-1905b",
        "edition": ("Budge, The Egyptian Heaven and Hell, Vol. II: The Short Form "
                    "of the Book Am-Tuat and the Book of Gates (1905)"),
        "archive_id": "egyptianheavenhe0002budg",
        "licence": "public domain",
        "extraction": "OCR full text; chapter headings only",
        "requires_verification": True,
        "verification_note": (
            "Structural data only. This scan is poor: hieroglyph runs are "
            "interleaved as noise through the body text. Gate names are taken "
            "from chapter headings set in capitals, which survive legibly; the "
            "per-gate guardian rosters were NOT extracted, because at this scan "
            "quality the result would be unreliable. Recover those from the page "
            "images or a better scan."
        ),
        "gates_identified": len(gates),
        "gates": [{"division": h, "gate_name": gates[h]} for h in sorted(gates)],
        "unplaced_gate_names": unpaired,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2))

    print(f"gates placed by division: {len(gates)}/12")
    for h in sorted(gates):
        print(f"  division {h:2d}  gate of {gates[h]}")
    if unpaired:
        print(f"  unplaced gate names ({len(unpaired)}): {', '.join(unpaired)}")
    print(f"-> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
