#!/usr/bin/env python3
"""Render 01-MASTER-INDEX.md and data/provenance-audit.md from the census.

Both outputs are generated — edit the source data or this script, never the
generated markdown. Run from the project root:

    python3 scripts/render-index.py
"""
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "wikipedia-list-raw.json"
CENSUS = ROOT / "data" / "master-index.json"

# Aggregators and self-published sites excluded per 00-README rule 3.
WEAK_HOSTS = [
    "seshkemet.weebly.com",
    "godchecker.com",
    "virtualclassroom.org",
    "touregypt.net",
    "ancientegyptonline.co.uk",
    "worldhistory.org",
]

THIN_DESC_CHARS = 15

HEAD = re.compile(
    r"^\*+\s*'''\s*(?:\[\[\s*([^\]|]+?)\s*(?:\|\s*([^\]]+?)\s*)?\]\]|([^']+?))\s*'''"
)


def bucket(name: str) -> str:
    first = name[0].upper()
    return first if first.isalpha() else "#"


def render_index(data) -> str:
    deities, groups = data["deities"], data["groups"]
    thin = [d for d in deities if len(d["description"]) < THIN_DESC_CHARS]

    by_letter = {}
    for d in deities:
        by_letter.setdefault(bucket(d["name"]), []).append(d)

    tiers = Counter(d["section"] for d in deities)

    out = [
        "# Master Index — the verified census",
        "",
        f"**{len(deities)} deities.** Extracted programmatically from the raw wikitext of",
        "Wikipedia's [List of Egyptian deities](https://en.wikipedia.org/wiki/List_of_Egyptian_deities)",
        f"(retrieved {date.today().isoformat()}) — no AI summarization in the loop, so every",
        "name below exists in the source. Machine-readable copy:",
        "`data/master-index.json`. Regenerate with `scripts/build-census.py`.",
        "",
        "The source list grades its own names by prominence; that grading is kept",
        "because it is a useful research-priority signal, not because it is a",
        "theological judgment:",
        "",
        "| Source grading | Count |",
        "|---|---|",
    ]
    for tier in ("Major deities", "Minor deities", "Lesser-known deities"):
        out.append(f"| {tier} | {tiers.get(tier, 0)} |")

    out += [
        "",
        f"**Thin attestation:** {len(thin)} of these carry a source description under",
        f"{THIN_DESC_CHARS} characters — often the whole of what survives. Per 00-README rule 5",
        "they are marked, not padded. Listed in full at the bottom of this file.",
        "",
        f"**Divine groups:** {len(groups)} named collectives (the Ennead, the Ogdoad, the",
        "forty-two Assessors of Maat, the gate and cavern deities of the Duat, the",
        "hour-deities of day and night…). Each expands into its own roster during",
        "research — see the end of this file and `02-PRIMARY-CORPORA.md`.",
        "",
        "---",
        "",
    ]

    for letter in sorted(by_letter):
        out.append(f"## {letter}")
        out.append("")
        for d in sorted(by_letter[letter], key=lambda x: x["name"].casefold()):
            desc = d["description"] or "_no description in source_"
            out.append(f"- **{d['name']}** — {desc}")
        out.append("")

    out += ["---", "", "## Divine groups", "",
            "Named collectives from the source list. Each is a roster to be expanded,",
            "not a single entry.", ""]
    for g in sorted(groups, key=lambda x: x["name"].casefold()):
        out.append(f"- **{g['name']}** — {g['description']}")

    out += ["", "---", "", "## Thin-attestation register", "",
            "Names whose source description is under "
            f"{THIN_DESC_CHARS} characters. These are the",
            "**attested-name-only** candidates: research confirms whether a primary",
            "text says more, and where it does not, the entry says so.", ""]
    for d in sorted(thin, key=lambda x: x["name"].casefold()):
        out.append(f"- **{d['name']}** — {d['description']}")

    return "\n".join(out) + "\n"


def render_audit() -> str:
    wikitext = json.load(open(RAW))["parse"]["wikitext"]
    flagged = []
    for line in wikitext.split("\n"):
        if not line.startswith("*"):
            continue
        m = HEAD.match(line)
        if not m:
            continue
        name = (m.group(2) or m.group(1) or m.group(3) or "").strip()
        hosts = re.findall(r"https?://(?:www\.)?([a-z0-9.-]+)", line)
        if not hosts:
            continue
        if all(any(k in h for k in WEAK_HOSTS) for h in hosts):
            flagged.append((name, sorted(set(hosts))))

    out = [
        "# Provenance audit — the contamination register",
        "",
        f"Generated {date.today().isoformat()} by `scripts/render-index.py`.",
        "",
        "Per 00-README rule 4. These census names carry **no web citation other than**",
        "an excluded aggregator, a self-published site, or a student project. That is",
        "not proof of fabrication — several may be perfectly real gods that Wikipedia",
        "happened to source badly. It means **unverified**: each needs a primary",
        "attestation (a spell number, a plate, a temple inscription) before it earns a",
        "normal entry, and an audit-verdict entry if none exists.",
        "",
        "This is the Egyptian counterpart of the yokai corpus's Komayō specimen —",
        "there, one hoax insertion; here, a cohort. Worn openly as proof of method.",
        "",
        f"**{len(flagged)} names flagged.**",
        "",
        "| Name | Only source(s) | Verdict |",
        "|---|---|---|",
    ]
    for name, hosts in flagged:
        out.append(f"| {name} | {', '.join(hosts)} | _unaudited_ |")

    out += [
        "",
        "## Verdict vocabulary",
        "",
        "- **attested** — a primary text names it; promote to a normal entry, citing that text.",
        "- **epithet, not a deity** — the name is a byname of a known god; merge and redirect.",
        "- **misreading** — a transliteration or copying error; document the chain.",
        "- **unsupported** — no attestation found; keep as an audit-verdict entry, badged",
        "  *suspected contamination*, with the search that failed recorded.",
        "",
        "Note: `worldhistory.org` (Ancient History Encyclopedia) is edited and is not in",
        "the same class as the others; names resting on it alone are listed for",
        "completeness and will usually resolve to **attested** once its own cited source",
        "is followed.",
    ]
    return "\n".join(out) + "\n"


def main():
    data = json.load(open(CENSUS))
    (ROOT / "01-MASTER-INDEX.md").write_text(render_index(data))
    (ROOT / "data" / "provenance-audit.md").write_text(render_audit())
    print("wrote 01-MASTER-INDEX.md and data/provenance-audit.md")


if __name__ == "__main__":
    main()
