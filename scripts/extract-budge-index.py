#!/usr/bin/env python3
"""Extract the combined index of Budge's *The Gods of the Egyptians* (1904).

This is the closest thing to a comprehensive public-domain roster of Egyptian
divine names that exists in machine-readable form. The index at the back of
Vol. II covers both volumes, alphabetically, with volume and page references.

**It is not a list of gods.** It is an index to a book, so it also contains
place names, nomes, classical and modern authors, and subject headings. Entries
are therefore emitted as *candidates* requiring triage, not as deities. The
`likely_kind` field is a cheap heuristic guess, not a finding.

The useful output is the comparison against the census: how many divine-name
candidates exist here that our 497-name list has never heard of.

    python3 scripts/extract-budge-index.py <gods-vol2.txt>
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "budge-index-candidates.json"

ENTRY = re.compile(
    r"([A-Z][A-Za-z\-\(\)\.' ]{1,40}?),\s*(i{1,3})\.\s*([\d,\s;\-]+)"
)

# Subject headings and non-deity classes that the index mixes in.
NOT_A_DEITY = re.compile(
    r"\b(nome|nomes|pyramid|papyrus|dynasty|temple of|zodiac|derivations?|"
    r"legend of|book of|chapter|list of|tomb|stele|inscription|museum|"
    r"kingdom|period|city of|island|lake|desert|province)\b", re.I,
)

# Classical and modern writers indexed alongside the gods.
AUTHORS = {
    "aelian", "jelian", "herodotus", "plutarch", "diodorus", "strabo",
    "pliny", "clement", "eusebius", "manetho", "josephus", "iamblichus",
    "porphyry", "plato", "zenodotus", "yannai", "champollion", "lepsius",
    "maspero", "brugsch", "naville", "erman", "wiedemann", "petrie",
    "mariette", "rawlinson", "birch", "renouf", "sethe", "griffith",
}

ROMAN = {"i": 1, "ii": 2, "iii": 3}


def slugify(name: str) -> str:
    s = name.lower()
    for a, b in [("ā", "a"), ("ē", "e"), ("ī", "i"), ("ō", "o"), ("ū", "u")]:
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def classify(name: str) -> str:
    low = name.lower().strip()
    if low in AUTHORS or any(low.startswith(a) for a in AUTHORS):
        return "author"
    if NOT_A_DEITY.search(name):
        return "subject or place"
    # Regnal numerals, with or without the trailing point the OCR often drops.
    if re.search(r"\s(?:[IVX]{1,6})\.?$", name):
        return "king or ruler"
    if re.search(r"\bgods?\b|\bgoddess\b", low):
        return "group or class"
    return "possible deity"


def main():
    text = Path(sys.argv[1]).read_text(errors="ignore")
    start = text.find("INDEX", 700_000)
    if start < 0:
        sys.exit("index not found")
    body = re.sub(r"\s+", " ", text[start:])

    seen, records = set(), []
    for m in ENTRY.finditer(body):
        name = re.sub(r"\s+", " ", m.group(1)).strip(" .,")
        if len(name) < 3 or name.isupper():
            continue
        slug = slugify(name)
        key = (slug, m.group(2))
        if not slug or key in seen:
            continue
        seen.add(key)
        records.append({
            "name": name,
            "slug": slug,
            "volume": ROMAN.get(m.group(2), None),
            "pages": m.group(3).strip(" ,;"),
            "likely_kind": classify(name),
        })

    census = json.loads((ROOT / "data" / "master-index.json").read_text())["deities"]
    census_slugs = {slugify(d["name"]) for d in census}

    # One name indexed in both volumes is one name, not two.
    candidates, seen_slug = [], set()
    for r in records:
        if r["likely_kind"] != "possible deity" or r["slug"] in seen_slug:
            continue
        seen_slug.add(r["slug"])
        candidates.append(r)
    novel = [r for r in candidates if r["slug"] not in census_slugs]
    known = [r for r in candidates if r["slug"] in census_slugs]

    payload = {
        "roster": "Index of Budge, The Gods of the Egyptians (1904) — name candidates",
        "source": "budge-1904",
        "edition": "Budge, The Gods of the Egyptians (1904), combined index to both volumes",
        "archive_id": "godsofegyptianso02budg",
        "licence": "public domain",
        "extraction": "OCR of the printed index",
        "requires_verification": True,
        "verification_note": (
            "These are INDEX ENTRIES, not attestations. The index mixes deities "
            "with places, nomes, kings, and classical authors; `likely_kind` is a "
            "crude heuristic, not a determination. Every candidate needs the cited "
            "page consulted before it becomes an entry. OCR errors in names are "
            "expected and common."
        ),
        "total_index_entries": len(records),
        "possible_deities": len(candidates),
        "note_deduplicated": "Candidates are deduplicated by slug across both volumes.",
        "already_in_census": len(known),
        "not_in_census": len(novel),
        "candidates": candidates,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2))

    from collections import Counter
    print(f"index entries parsed : {len(records)}")
    for k, n in Counter(r["likely_kind"] for r in records).most_common():
        print(f"    {k:18s} {n}")
    print(f"\npossible deities     : {len(candidates)}")
    print(f"  already in census  : {len(known)}")
    print(f"  NOT in census      : {len(novel)}")
    print(f"\nsample of names the census has never heard of:")
    for r in novel[:20]:
        print(f"    {r['name']:28s} (vol {r['volume']}, p. {r['pages'][:20]})")
    print(f"\n-> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
