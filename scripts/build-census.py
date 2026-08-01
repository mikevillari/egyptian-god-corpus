#!/usr/bin/env python3
"""Deterministic census extractor for the Egyptian God corpus.

Parses raw wikitext from Wikipedia's "List of Egyptian deities" — no AI
summarization in the loop, per 00-README rule 4. Every name in the output
exists verbatim in the source.

Usage:  python3 build_census.py <wikitext.json> <out.json>
"""
import json
import re
import sys


def strip_refs(s: str) -> str:
    """Remove <ref>…</ref>, <ref …/>, and any nested {{templates}}."""
    s = re.sub(r"<ref[^>]*/\s*>", "", s)
    s = re.sub(r"<ref.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"<ref[^>]*>.*$", "", s, flags=re.S)  # unclosed (truncated) ref
    s = re.sub(r"<ref\b.*$", "", s, flags=re.S)      # ref opening that spans lines
    s = re.sub(r"<[^>]*$", "", s)                    # any dangling tag at EOL
    # nested-safe template removal
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    return s


def strip_markup(s: str) -> str:
    """Flatten wikilinks, bold/italic, HTML comments, stray tags."""
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", s)   # [[Target|Display]]
    s = re.sub(r"\[\[([^\]]*)\]\]", r"\1", s)            # [[Name]]
    s = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", s)  # [url label]
    s = re.sub(r"\[https?://\S+\]", "", s)
    s = re.sub(r"'''''|'''|''", "", s)
    s = re.sub(r"</?[a-zA-Z][^>]*>", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip(" \t*–-—:;,")


# '''[[Target|Display]]''' or '''[[Name]]''' or '''Name''' at bullet head
HEAD = re.compile(
    r"^\*+\s*'''\s*(?:\[\[\s*(?P<target>[^\]|]+?)\s*(?:\|\s*(?P<display>[^\]]+?)\s*)?\]\]|(?P<plain>[^']+?))\s*'''"
)


def parse(wikitext: str):
    entries, groups = [], []
    section = subsection = ""
    seen = set()

    for raw in wikitext.split("\n"):
        line = raw.rstrip()

        h = re.match(r"^(={2,4})\s*(.+?)\s*\1\s*$", line)
        if h:
            level, title = len(h.group(1)), h.group(2)
            if level == 2:
                section, subsection = title, ""
            else:
                subsection = title
            continue

        if not line.startswith("*"):
            continue
        if section in ("Citations", "Works cited", "Further reading", ""):
            continue

        m = HEAD.match(line)
        if not m:
            continue

        target = (m.group("target") or "").strip()
        name = strip_markup(m.group("display") or target or m.group("plain") or "")
        if not name:
            continue

        # description = everything after the bolded head, minus the dash
        tail = line[m.end():]
        tail = re.sub(r"^\s*[–—\-:]\s*", "", tail)
        desc = strip_markup(strip_refs(tail))

        rec = {
            "name": name,
            "section": section,
            "subsection": subsection,
            "description": desc,
            "wikipedia": target or name,
        }

        if section == "Groups of deities":
            groups.append(rec)
            continue

        key = name.casefold()
        if key in seen:                      # de-dupe, keep first occurrence
            continue
        seen.add(key)
        entries.append(rec)

    return entries, groups


def main():
    src, out = sys.argv[1], sys.argv[2]
    wikitext = json.load(open(src))["parse"]["wikitext"]
    entries, groups = parse(wikitext)

    json.dump(
        {"deities": entries, "groups": groups},
        open(out, "w"),
        ensure_ascii=False,
        indent=2,
    )

    print(f"deities: {len(entries)}   groups: {len(groups)}")
    from collections import Counter
    for k, v in Counter((e["section"], e["subsection"]) for e in entries).items():
        print(f"  {k[0]} / {k[1]}: {v}")
    print("\nno-description records:",
          sum(1 for e in entries if not e["description"]))


if __name__ == "__main__":
    main()
