#!/usr/bin/env python3
"""Check pages/*.md for route collisions and subject overlap.

This exists because a whole page was written for a division that already had one, and
nothing caught it. `DOC_PAGES` and `PAGE_ROUTES` are plain dicts: registering a second
page on an existing route **silently overwrites the first key** — no error, no warning,
and the build simply emits one page instead of two. The loss was visible only because
the page count failed to increase (C258).

`check-duplicates.py` guards entries. Nothing guarded pages. This does.

Three checks:
  1. route collisions — two page slugs mapped to the same URL, in either registry
  2. registration gaps — a pages/*.md with no route, or a route with no file
  3. subject overlap — titles sharing distinctive words, as a soft prompt to look

    python3 scripts/check-pages.py
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STOP = {"the", "of", "and", "a", "in", "to", "for", "on", "at", "not", "who", "what",
        "page", "gods", "goddesses", "egyptian", "division", "companies"}


def registry(path, name):
    """Pull a {slug: route} mapping out of a python dict literal in a source file."""
    src = (ROOT / path).read_text()
    m = re.search(name + r"\s*=\s*\{(.*?)\n\}", src, re.S)
    if not m:
        return {}
    out = {}
    for k, v in re.findall(r'"([a-z0-9\-]+)"\s*:\s*\(?\s*"(/[^"]*)"', m.group(1)):
        out[k] = v
    return out


def main():
    routes = registry("site/md.py", "PAGE_ROUTES")
    docs = registry("site/build.py", "DOC_PAGES")
    related = registry("site/build.py", "RELATED_ROUTES")
    files = {p.stem for p in (ROOT / "pages").glob("*.md")}

    # Not every page builds through DOC_PAGES. Two predate it and are still rendered by
    # bespoke code (build.py says so at the DOC_PAGES definition), and one is an internal
    # production doc deliberately given no route. A first version of this script reported
    # all three as unregistered — three false positives out of three reports, in a script
    # written to catch a false negative. Verified before trusting; see C263.
    BESPOKE = {s for s, r in related.items() if r}           # rendered elsewhere, has a route
    NEVER_LINKED = set(re.findall(r'"([a-z0-9\-]+)"\s*:\s*None', (ROOT / "site/build.py").read_text()))
    exempt = BESPOKE | NEVER_LINKED
    problems = 0

    # 1. Route collisions — the failure that motivated this script.
    for label, reg in (("PAGE_ROUTES", routes), ("DOC_PAGES", docs)):
        byroute = defaultdict(list)
        for slug, route in reg.items():
            byroute[route].append(slug)
        for route, slugs in sorted(byroute.items()):
            if len(slugs) > 1:
                problems += 1
                print(f"  ROUTE COLLISION  {label} {route}")
                for s in slugs:
                    print(f"      {s}")
                print("      -> one of these silently overwrites the other; the build "
                      "emits a single page")

    # 2. Registration gaps.
    for slug in sorted(files - set(docs) - exempt):
        problems += 1
        print(f"  UNREGISTERED     pages/{slug}.md has no DOC_PAGES entry — it will not build")
    for slug in sorted(set(docs) - files):
        problems += 1
        print(f"  MISSING FILE     DOC_PAGES has {slug} but pages/{slug}.md does not exist")

    # 3. Dead files — a pages/*.md that is NOT the source of its live route, because the
    #    route is rendered from data by bespoke code. Editing such a file is a silent
    #    no-op: the build reports "0 written" and the change never appears (C264).
    # A page in RELATED_ROUTES is merely link-addressable — nearly all of them also build
    # from markdown via DOC_PAGES and are perfectly alive. The dead ones are those with a
    # route but NO DOC_PAGES entry: something else renders them. A first cut flagged all
    # 20 RELATED_ROUTES pages as dead, which was the second false-positive round in this
    # script in one sitting (C263).
    for slug in sorted((BESPOKE & files) - set(docs)):
        print(f"  DEAD FILE        pages/{slug}.md is not the source of {related[slug]} — "
              f"that route renders from data. Edits here do nothing.")

    # 4. Subject overlap — advisory only. Two pages sharing distinctive title words are
    #    worth a look before a third is written on the same subject.
    words = {}
    for slug in sorted(files):
        head = (ROOT / "pages" / f"{slug}.md").read_text()[:200]
        t = re.search(r"^#\s+(.+)$", head, re.M)
        title = t.group(1) if t else slug
        words[slug] = {w for w in re.findall(r"[a-z]{4,}", title.lower()) if w not in STOP}
    seen = set()
    for a in sorted(words):
        for b in sorted(words):
            if a >= b or (a, b) in seen:
                continue
            seen.add((a, b))
            shared = words[a] & words[b]
            if shared:
                print(f"  overlap?         {a}  ~  {b}   (shared: {', '.join(sorted(shared))})")

    print(f"\n{len(files)} pages | {problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
