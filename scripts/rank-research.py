#!/usr/bin/env python3
"""Rank the stubs by how much documented tradition actually exists.

The retelling pass ended with a clear question: which of the 460 stubs could
support a real entry, and which have nothing behind them at all? Guessing that
from the names is exactly the kind of thing this reference refuses to do.

So: measure it. Article length on the aggregate list is a crude proxy, but a
defensible one — **for research priority only, never for attestation**. A long
article means somebody has documented this; it does not mean the documentation
is good.

The important second step is the relevance check. The census's own links
mislink badly: `Sed` points at the Unix stream editor, `Ur` at the Sumerian
city, `Menu` at restaurant menus, `Pelican` at the bird. Those inflate the
ranking and have to be caught, not inherited.

    python3 scripts/rank-research.py
"""
import argparse
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "research-priority.json"
UA = "NightParadeResearch/1.0 (mikevillari@gmail.com)"
API = "https://en.wikipedia.org/w/api.php"

EGYPT = re.compile(r"egypt|nile|pharaoh|nome\b|hieroglyph|coptic|thebes|memphis|"
                   r"karnak|abydos|dendera|ptolemaic|deity of ancient", re.I)


def api(**params):
    params.setdefault("format", "json")
    params.setdefault("formatversion", "2")
    params.setdefault("action", "query")
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return json.loads(urllib.request.urlopen(req, timeout=45).read())


def batched(seq, n):
    for i in range(0, len(seq), n):
        yield seq[i:i + n]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cached", action="store_true",
                        help="Report current stub tiers against the saved census without rewriting it")
    args = parser.parse_args()
    entries = json.loads((ROOT / "data" / "entries.json").read_text())["entries"]
    census = {d["name"]: d for d in
              json.loads((ROOT / "data" / "master-index.json").read_text())["deities"]}

    stubs = [e for e in entries if e.get("grade") == "stub"]
    if args.cached:
        saved = json.loads(OUT.read_text())
        tiers = {r["slug"]: r["tier"] for r in saved["entries"]}
        counts = {}
        for e in stubs:
            tier = tiers.get(e["slug"], "unranked")
            counts[tier] = counts.get(tier, 0) + 1
        print(f"{len(stubs)} current stubs against {len(tiers)} saved rankings")
        for tier, n in sorted(counts.items()):
            print(f"  {n:4d}  {tier}")
        return

    targets = []
    for e in stubs:
        c = census.get(e["display_name"])
        targets.append((e["slug"], e["display_name"],
                        (c.get("wikipedia") if c else None) or e["display_name"]))

    info = {}
    for chunk in batched(targets, 40):
        titles = "|".join(t for _, _, t in chunk)
        try:
            d = api(titles=titles, prop="info|extracts", exintro=1,
                    explaintext=1, exlimit="max", redirects=1)
        except Exception as ex:
            raise SystemExit(f"Batch failed, keeping existing rankings: {ex}") from ex
        for p in d["query"]["pages"]:
            info[p["title"]] = {
                "missing": bool(p.get("missing")),
                "length": p.get("length", 0),
                "extract": re.sub(r"\s+", " ", p.get("extract", ""))[:300],
            }
        time.sleep(0.35)

    ranked = []
    for slug, name, title in targets:
        d = info.get(title) or {}
        # follow the redirect Wikipedia actually resolved to, if we can find it
        if not d:
            for k, v in info.items():
                if k.lower() == title.lower():
                    d = v
                    break
        length = 0 if d.get("missing", True) else d.get("length", 0)
        extract = d.get("extract", "")
        relevant = bool(EGYPT.search(extract)) if extract else False
        ranked.append({
            "slug": slug, "display_name": name, "wikipedia": title,
            "article_bytes": length,
            "egypt_relevant": relevant,
            "mislinked": bool(length > 4000 and extract and not relevant),
            "snippet": extract[:160],
        })

    def tier(r):
        if r["mislinked"]:
            return "mislinked — census target is the wrong article"
        if r["article_bytes"] == 0:
            return "no article — nothing to research from here"
        if r["article_bytes"] < 4000:
            return "thin — a paragraph at best"
        if r["article_bytes"] < 12000:
            return "moderate — a real entry is possible"
        return "substantial — clear research target"

    for r in ranked:
        r["tier"] = tier(r)

    order = ["substantial — clear research target",
             "moderate — a real entry is possible",
             "thin — a paragraph at best",
             "no article — nothing to research from here",
             "mislinked — census target is the wrong article"]
    ranked.sort(key=lambda r: (order.index(r["tier"]), -r["article_bytes"]))

    payload = {
        "about": "Research priority for stub entries, by how much documented tradition exists.",
        "method": ("Article length on the aggregate list, plus a relevance check on the "
                   "opening text. Length is a proxy for how much someone has written, "
                   "NOT for whether it is well sourced."),
        "hard_limit": ("This ranks RESEARCH PRIORITY only. It never establishes attestation, "
                       "and a high rank does not raise an entry's grade. Only finding the "
                       "name in a dated primary source does that."),
        "mislink_note": ("The census's own links are unreliable: Sed → the Unix stream "
                         "editor, Ur → the Sumerian city, Menu → restaurant menus, Pelican "
                         "→ the bird. Flagged rather than inherited."),
        "counts": {t: sum(1 for r in ranked if r["tier"] == t) for t in order},
        "entries": ranked,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2))

    print(f"{len(ranked)} stubs ranked -> {OUT.relative_to(ROOT)}\n")
    for t in order:
        print(f"  {payload['counts'][t]:4d}  {t}")
    print("\ntop research targets:")
    for r in ranked[:25]:
        if r["tier"].startswith("substantial"):
            print(f"    {r['slug']:22s} {r['article_bytes']//1000:3d}kB  {r['snippet'][:70]}")


if __name__ == "__main__":
    main()
