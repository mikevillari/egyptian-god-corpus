#!/usr/bin/env python3
"""Derive the machine-readable layer from the markdown entries.

The markdown in `entries/` is the source of truth. This produces
`data/entries/<slug>.json` plus a combined `data/entries.json` for the public
repo — never the other way round. Do not hand-edit anything it writes.

    python3 scripts/build-json.py
"""
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTRIES = ROOT / "entries"
RETELLINGS = ROOT / "retellings"
OUT_DIR = ROOT / "data" / "entries"

# "duplicate" is not a research grade — it marks a slug that is the same deity as
# another under a different transliteration, kept as a pointer so the census roster
# stays complete. It must not count as a stub or the research queue will keep offering
# work that is already done; that is exactly how serket/serqet cost a batch.
GRADES = {"●": "full", "◐": "partial", "○": "name-only", "⚠": "audit", "☐": "stub",
          "⧉": "duplicate"}

TITLE = re.compile(r"^#\s*(?P<display>[^(—\n]+?)\s*(?:\((?P<headword>[^)]+)\))?\s*(?:—\s*(?P<epithet>.+))?$")
# A header line may carry several fields separated by ' · ':
#   **Status:** ● full (…) · **Badge:** Old Kingdom · **Chips:** living practice
# Stop each value at the next '· **Key:**' so the fields don't swallow each other,
# while leaving ' · ' that merely separates values (cult centres) intact.
FIELD = re.compile(
    r"\*\*(?P<key>[^:*]+):\*\*\s*(?P<value>.*?)(?=\s*·\s*\*\*[^:*]+:\*\*|$)"
)
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def split_list(value: str):
    """Header fields use ' · ' as the separator."""
    parts = [p.strip() for p in value.split("·")]
    return [p for p in parts if p]


def strip_links(s: str) -> str:
    return LINK.sub(r"\1", s).strip()


def parse_sections(lines):
    """Return {heading: body} for '## ' headings, preserving order."""
    sections, current, buf = {}, None, []
    for line in lines:
        m = re.match(r"^##\s+(.*)$", line)
        if m:
            if current:
                sections[current] = "\n".join(buf).strip()
            current, buf = m.group(1).strip(), []
        elif current:
            buf.append(line)
    if current:
        sections[current] = "\n".join(buf).strip()
    return sections


def parse_attestations(body: str):
    rows = []
    for line in body.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 3:
            continue
        if cells[0].lower() in ("source", "---") or set(cells[0]) <= {"-"}:
            continue
        rows.append({
            "source": cells[0].strip("`"),
            "locus": cells[1],
            "attests": cells[2],
        })
    return rows


def parse_bullets(body: str):
    return [re.sub(r"^[-*]\s*", "", l).strip()
            for l in body.splitlines() if l.strip().startswith(("-", "*"))]


def parse_retelling(slug: str):
    """The on-ramp block. Optional leading directives set the eyebrow, heading,
    and a synthesis-note override; everything after is prose."""
    f = RETELLINGS / f"{slug}.md"
    if not f.exists():
        return None
    eyebrow, heading, note = "The myth, retold", "The story as it is told", ""
    body = []
    for line in f.read_text().splitlines():
        st = line.strip()
        if st.startswith(":eyebrow:"):
            eyebrow = st[len(":eyebrow:"):].strip()
        elif st.startswith(":heading:"):
            heading = st[len(":heading:"):].strip()
        elif st.startswith(">") and not body:
            note = (note + " " + st.lstrip("> ").strip()).strip()
        else:
            body.append(line)
    text = "\n".join(body).strip()
    if not text:
        return None
    return {"eyebrow": eyebrow, "heading": heading,
            "note_override": note, "body": text,
            "words": len(text.split())}


def parse_entry(path: Path):
    text = path.read_text()
    generated = "<!-- generated" in text
    lines = [l for l in text.splitlines() if not l.startswith("<!--")]

    title_line = next((l for l in lines if l.startswith("# ")), "")
    m = TITLE.match(title_line)
    display = (m.group("display") or "").strip() if m else path.stem
    headword = (m.group("headword") or "").strip() if m and m.group("headword") else None
    epithet = (m.group("epithet") or "").strip() if m and m.group("epithet") else None
    # The epithet is consumed as PLAIN TEXT everywhere — html.escape()d into the index
    # listing and the entry header, and dropped unescaped into the meta description and
    # the schema.org JSON-LD. None of those render markdown, so a duplicate entry titled
    # `# Anuket — see [Anqet](anqet.md)` published the literal string "see [Anqet](anqet.md)"
    # on the page, in <title>, and in the structured data a search engine reads. Fifteen
    # pages were doing it, including /gods/, which is in the top nav (C452).
    #
    # The markdown in the source is correct — the entry body wants a real link. Only the
    # extracted epithet needs flattening, and doing it here fixes every consumer at once.
    if epithet:
        epithet = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", epithet)

    fields = {}
    for line in lines:
        if line.startswith("## "):
            break
        for fm in FIELD.finditer(line):
            fields[fm.group("key").strip().lower()] = fm.group("value").strip()

    status_raw = fields.get("status", "")
    symbol = next((s for s in GRADES if s in status_raw), None)
    grade = GRADES.get(symbol)
    date_m = re.search(r"\((\d{4}-\d{2}-\d{2})", status_raw)

    sections = parse_sections(lines)

    record = {
        "slug": path.stem,
        "display_name": display,
        "headword": headword,
        "epithet": epithet,
        "grade": grade,
        "status_date": date_m.group(1) if date_m else None,
        "generated": generated,
        "badge": fields.get("badge"),
        "chips": split_list(fields.get("chips", "")),
        "also_known_as": [a.strip() for a in re.split(r"[;·]", fields.get("also known as", "")) if a.strip()],
        "domains": [d.strip() for d in fields.get("domains", "").split(",") if d.strip()],
        "cult_centres": split_list(fields.get("cult centres", "")),
        "iconography": fields.get("iconography"),
        "family": split_list(fields.get("family", "")),
        "related": [strip_links(r) for r in split_list(fields.get("related", ""))],
        # A named divine company this entry belongs to (census `groups`). Distinct
        # from `related`: the group page carries the comparative argument, so the
        # entry can stay short without the reader losing it.
        "group": strip_links(fields.get("group", "")) or None,
        "sections": {k: v for k, v in sections.items()
                     if k not in ("Primary attestations", "Sources", "Open threads",
                                  "Art notes", "Investigated claims")},
        # Unverified working material. Kept in its own field and never merged
        # into `attestations` — see ENTRY-FORMAT.md §3b.
        "investigated_claims": {
            "verified": False,
            "body": sections["Investigated claims"],
        } if "Investigated claims" in sections else None,
        "retelling": parse_retelling(path.stem),
        "attestations": parse_attestations(sections.get("Primary attestations", "")),
        "sources": parse_bullets(sections.get("Sources", "")),
        "open_threads": parse_bullets(sections.get("Open threads", "")),
        "art_notes": parse_bullets(sections.get("Art notes", "")),
    }
    return {k: v for k, v in record.items() if v not in (None, [], {}, "")}


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Write only what actually changed, and delete only what no longer exists.
    # The previous version unlinked all 534 files and rewrote them every run —
    # over a thousand filesystem events per build, which in this iCloud-synced
    # folder produced conflict copies by the hundred.
    records, written, unchanged = [], 0, 0
    for path in sorted(ENTRIES.glob("*.md")):
        rec = parse_entry(path)
        out = OUT_DIR / f"{rec['slug']}.json"
        body = json.dumps(rec, ensure_ascii=False, indent=2)
        if out.exists() and out.read_text() == body:
            unchanged += 1
        else:
            out.write_text(body)
            written += 1
        records.append(rec)

    current = {f"{r['slug']}.json" for r in records}
    removed = 0
    for stale in OUT_DIR.glob("*.json"):
        if stale.name not in current:
            stale.unlink()
            removed += 1

    combined = {
        "project": "Egyptian God Research",
        "generated": date.today().isoformat(),
        "licence": "prose CC BY-SA; underlying primary texts public domain",
        "count": len(records),
        "grades": {g: sum(1 for r in records if r.get("grade") == g)
                   for g in sorted(set(GRADES.values()))},
        "with_investigated_claims": sum(1 for r in records if r.get("investigated_claims")),
        "with_retelling": sum(1 for r in records if r.get("retelling")),
        "field_notes": {
            "attestations": "Source, locus and specific claim supported. Check the grade and any qualifications before citing.",
            "stub": "Unverified. The searched-not-found chip marks a documented search without a secure identification.",
            "duplicate": "An alternate spelling or roster pointer. Follow the reference to its main treatment.",
            "investigated_claims": "Unverified working material. NOT citable as fact; "
                                   "expected to change. See ENTRY-FORMAT.md section 3b.",
        },
        "entries": records,
    }
    (ROOT / "data" / "entries.json").write_text(
        json.dumps(combined, ensure_ascii=False, indent=2)
    )

    print(f"entry JSON: {written} written, {unchanged} unchanged"
          + (f", {removed} removed" if removed else "")
          + f" -> data/entries/ ({len(records)} total)")
    for g, n in combined["grades"].items():
        print(f"  {g:10s} {n}")


if __name__ == "__main__":
    main()
