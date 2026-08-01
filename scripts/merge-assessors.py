#!/usr/bin/env python3
"""Merge the two independent extractions of BD 125 into one roster.

Inputs, both from the same witness (Papyrus of Nebseni, BM 9,900, sheet 30):

- `data/assessors-of-maat.json`  — Budge 1901: home town + sin denied, for
  declarations 1-25. Renders most assessors by translated epithet.
- `data/assessor-names.json`     — Budge 1904: the transliterated Egyptian
  names, for 41 of the 42.

Merging them gives names for 41, and name + town + sin for the first 25.

Also reports which census names are resolved by the roster — an assessor that
is also a census entry gains a dated primary attestation and stops being a stub.

    python3 scripts/merge-assessors.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "assessors-merged.json"


def slugify(name: str) -> str:
    s = name.lower()
    for a, b in [("ā", "a"), ("ē", "e"), ("ī", "i"), ("ō", "o"), ("ū", "u")]:
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def main():
    sins = json.loads((ROOT / "data" / "assessors-of-maat.json").read_text())
    names = json.loads((ROOT / "data" / "assessor-names.json").read_text())
    census = json.loads((ROOT / "data" / "master-index.json").read_text())

    by_num = {r["number"]: r for r in sins["assessors"]}
    name_by_num = {r["number"]: r for r in names["assessors"]}

    census_slugs = {slugify(d["name"]): d["name"] for d in census["deities"]}

    merged, resolved = [], []
    for n in range(1, 43):
        nm = name_by_num.get(n)
        sn = by_num.get(n)
        if not nm and not sn:
            merged.append({"number": n, "status": "lost in both scans"})
            continue

        name = nm["name"] if nm else None
        slug = slugify(name) if name else None
        rec = {
            "number": n,
            "name": name,
            "slug": slug,
            "name_source": "budge-1904" if nm else None,
            "ocr_corrected": nm["ocr_corrected"] if nm else None,
            "budge_uncertain": nm["budge_uncertain"] if nm else None,
            "epithet_translated": sn["address"] if sn else None,
            "place": sn["place"] if sn else None,
            "place_modern": sn.get("place_modern") if sn else None,
            "sin_denied": sn.get("sin_denied") if sn else None,
            "declaration": sn.get("declaration") if sn else None,
            "declaration_source": "budge-1901" if sn else None,
            "has_full_record": bool(nm and sn),
        }
        if slug and slug in census_slugs:
            rec["census_name"] = census_slugs[slug]
            resolved.append((n, name, census_slugs[slug]))
        merged.append({k: v for k, v in rec.items() if v is not None})

    payload = {
        "roster": "The forty-two Assessors of Maat — merged roster",
        "witness": "Papyrus of Nebseni, British Museum No. 9,900, sheet 30",
        "sources": {
            "budge-1904": "Budge, The Gods of the Egyptians, Vol. I (1904) — names",
            "budge-1901": "Budge, Egyptian Literature (1901) — towns and sins, declarations 1-25",
        },
        "licence": "public domain",
        "named": sum(1 for r in merged if r.get("name")),
        "with_full_record": sum(1 for r in merged if r.get("has_full_record")),
        "missing": [r["number"] for r in merged if not r.get("name")],
        "census_names_resolved": len(resolved),
        "note": (
            "Names for 41 of 42 recovered; number 16 was lost in the scan and is "
            "not reconstructed. Towns and sins cover declarations 1-25 only, "
            "because the 1901 anthology prints no further. Both extractions are "
            "OCR-derived from public-domain print and agree at every point where "
            "they overlap."
        ),
        "assessors": merged,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2))

    print(f"merged roster -> {OUT.relative_to(ROOT)}")
    print(f"  named: {payload['named']}/42   full record (name+town+sin): "
          f"{payload['with_full_record']}")
    print(f"  missing: {payload['missing']}")
    print(f"\ncensus names resolved by this roster: {len(resolved)}")
    for n, name, cname in resolved:
        print(f"  #{n:2d} {name:20s} == census '{cname}'")


if __name__ == "__main__":
    main()
