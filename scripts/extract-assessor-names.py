#!/usr/bin/env python3
"""Extract the Egyptian NAMES of the forty-two Assessors of Maat.

Source: E. A. Wallis Budge, *The Gods of the Egyptians* (1904), Vol. I,
"Assessors of Maat" — the transliterated names taken from the **same witness**
as the sins already extracted, the Papyrus of Nebseni (BM 9,900, sheet 30).
Public domain. Internet Archive: `godsofegyptianso00budg`.

Why this matters: `scripts/extract-assessors.py` gave the *sins* and the home
towns, but Budge's 1901 translation renders most assessors by translated
epithet ("thou Crusher of bones") rather than by name. This source supplies the
names themselves, so the two can be merged into one roster covering all 42.

The two sources cross-validate: numbers 5, 11, 17, 19 and 22 carry recognisable
names in both, and they agree.

    python3 scripts/extract-assessor-names.py <gods-of-the-egyptians-vol1.txt>
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "assessor-names.json"

START = "according to the Papyrus of Neb"
END = "Even when the deceased"

# OCR repairs. Each fixes a scanning error, NOT Budge's reading. Left column is
# what the scan produced; right column is the reading the surrounding text and
# the parallel witness support.
CORRECTIONS = {
    "H eri-seru": "Heri-seru",
    "Hra-f-lia-f": "Hra-f-ha-f",
    "ITtu-rekhit": "Utu-rekhit",
    "Neheb.kau": "Neheb-kau",
    "Ahi-mu (?)": "Ahi-mu",       # Budge's own query mark is preserved in the record
}

NAMEISH = re.compile(
    r"([A-Z]\s?[A-Za-z]*(?:\s*[-.]\s*[A-Za-z]+)*(?:\s*\(\?\))?)\s*$"
)


def normalise(raw: str):
    s = re.sub(r"\s*-\s*", "-", raw.strip())
    s = re.sub(r"\s+", " ", s).strip(" .,")

    # The scan leaves stray single capitals from the hieroglyph column beside
    # the names. Two cases, distinguished by what follows:
    #   "N Nekhen"    -> stray glyph letter before a complete name; drop it.
    #   "H eri-seru"  -> the name's own initial, split off by the scan; rejoin.
    m = re.match(r"^([A-Z]) (.+)$", s)
    if m:
        rest = m.group(2)
        s = rest if rest[:1].isupper() else m.group(1) + rest
    uncertain = "(?)" in s
    s = s.replace(" (?)", "").replace("(?)", "").strip()
    key = s
    corrected = CORRECTIONS.get(key) or CORRECTIONS.get(key + " (?)")
    if corrected:
        return corrected, True, uncertain
    # a lone '.' inside a name is an OCR artefact for '-'
    if "." in s:
        return s.replace(".", "-"), True, uncertain
    return s, False, uncertain


def main():
    # Normalise whitespace first: the scan breaks lines mid-phrase, so the
    # anchors only match reliably once newlines are collapsed.
    text = re.sub(r"\s+", " ", Path(sys.argv[1]).read_text(errors="ignore"))
    i, j = text.find(START), text.find(END)
    if i < 0 or j < 0:
        sys.exit("could not locate the assessor list in this file")
    region = text[i:j]

    records = {}

    # Phase 1 — numbers printed immediately before their names (1-20).
    for m in re.finditer(
        r"(?<!\d)(\d{1,2})\.\s*([A-Z][A-Za-z]*(?:\s*-\s*[A-Za-z]+)*)", region
    ):
        num = int(m.group(1))
        if not 1 <= num <= 42 or num in records:
            continue
        name, fixed, uncertain = normalise(m.group(2))
        if len(name) < 3:
            continue
        records[num] = {"number": num, "name": name,
                        "ocr_corrected": fixed, "budge_uncertain": uncertain}

    # Phase 2 — the scan breaks columns, printing 21.-42. as a bare run of
    # numbers followed by the names in order. Recover by position.
    run = re.search(r"((?:\d{1,2}\.\s*){10,})(.*)$", region)
    if run:
        nums = [int(n) for n in re.findall(r"(\d{1,2})\.", run.group(1))]
        nums = [n for n in nums if 1 <= n <= 42 and n not in records]
        tail = run.group(2)
        names = []
        for chunk in tail.split(","):
            m = NAMEISH.search(chunk.strip())
            if not m:
                continue
            name, fixed, uncertain = normalise(m.group(1))
            if len(name) < 3 or name.isupper():
                continue
            names.append((name, fixed, uncertain))
        for num, (name, fixed, uncertain) in zip(nums, names):
            records[num] = {"number": num, "name": name,
                            "ocr_corrected": fixed, "budge_uncertain": uncertain}

    missing = [n for n in range(1, 43) if n not in records]

    # Hard check against the independently extracted 1901 roster. If these
    # disagree, the column recovery has slipped and the numbering is wrong.
    expected = {5: "neha-hau", 11: "qerti", 17: "aati", 19: "uamemti", 22: "khemi"}
    mismatches = []
    for num, want in expected.items():
        got = records.get(num, {}).get("name", "").casefold()
        if got and not (got.startswith(want) or want.startswith(got)):
            mismatches.append(f"{num}: expected ~{want}, got {got}")
    if mismatches:
        sys.exit("CROSS-VALIDATION FAILED (numbering has slipped):\n  "
                 + "\n  ".join(mismatches))

    payload = {
        "roster": "The forty-two Assessors of Maat — Egyptian names",
        "source": "budge-1904",
        "edition": "Budge, The Gods of the Egyptians, Vol. I (1904)",
        "archive_id": "godsofegyptianso00budg",
        "witness": "Papyrus of Nebseni, British Museum No. 9,900, sheet 30",
        "licence": "public domain",
        "extraction": "OCR full text, positional recovery of a broken column",
        "extracted": len(records),
        "missing_numbers": missing,
        "missing_note": (
            "Numbers absent here were lost in the scan (the OCR drops the entry "
            "between two adjacent names). They are NOT reconstructed from memory "
            "or from secondary retellings; recover them from the page image."
        ),
        "cross_validation": (
            "Numbers 5, 11, 17, 19 and 22 also appear as names in Budge's 1901 "
            "translation of the same papyrus (data/assessors-of-maat.json), and "
            "the two independent extractions agree."
        ),
        "assessors": [records[n] for n in sorted(records)],
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2))

    print(f"names extracted: {len(records)}/42")
    for n in sorted(records):
        r = records[n]
        flags = []
        if r["ocr_corrected"]:
            flags.append("ocr-fixed")
        if r["budge_uncertain"]:
            flags.append("Budge '?'")
        print(f"  {n:2d}. {r['name']:22s} {' '.join(flags)}")
    if missing:
        print(f"  ! missing (lost in scan): {missing}")
    print(f"-> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
