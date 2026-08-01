#!/usr/bin/env python3
"""Verify every internal link and asset reference in the built site resolves.

The loop spec requires "0 broken links" every batch. Before this script that was
checked by hand, which meant it was checked inconsistently. Run it after
site/build.py.

Exits non-zero if anything is broken, so it can gate a build.
"""
import re, sys
from pathlib import Path
from urllib.parse import unquote, urldefrag

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "site" / "dist.nosync"

ATTR = re.compile(r'(?:href|src)\s*=\s*["\']([^"\']+)["\']', re.I)
EXTERNAL = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//|#)", re.I)


# Markdown link syntax surviving into built HTML. Anchored on the `](` + `.md)` shape so
# it cannot fire on ordinary prose containing brackets.
MD_LINK = re.compile(r"\[[^\]\n]{1,80}\]\([^)\n]{1,120}\.md\)")


def targets(html: str):
    for raw in ATTR.findall(html):
        raw = raw.strip()
        if not raw or EXTERNAL.match(raw):
            continue
        # Strip the fragment AND the query string. Static assets carry a ?v= content
        # hash for cache-busting, and resolving "main.css?v=90a5d84bb8" as a literal
        # filename reported 2025 broken links on a site with none (C480).
        yield unquote(urldefrag(raw)[0].split("?", 1)[0])


def resolve(page: Path, target: str) -> Path:
    if target.startswith("/"):
        base = DIST / target.lstrip("/")
    else:
        base = (page.parent / target).resolve()
    return base


def main() -> int:
    if not DIST.exists():
        print(f"no build at {DIST.relative_to(ROOT)} — run site/build.py first")
        return 1

    pages = sorted(DIST.rglob("*.html"))
    broken, checked = [], 0
    linked = set()          # pages that at least one OTHER page points at
    unrendered = []         # markdown syntax that reached the built page as literal text

    for page in pages:
        html = page.read_text(errors="ignore")
        # A field extracted from markdown and then inserted as plain text publishes its
        # own syntax. Fifteen pages carried `see [Anqet](anqet.md)` verbatim — in the
        # visible listing on /gods/, in <title>, and in the schema.org description a
        # search engine reads — because the epithet is html.escape()d, never rendered.
        # Nothing caught it: the link checker only asked whether hrefs resolved, and a
        # markdown link is not an href (C452).
        for m in MD_LINK.finditer(html):
            unrendered.append((page.relative_to(DIST), m.group(0)))
        for target in targets(html):
            if not target:
                continue
            checked += 1
            path = resolve(page, target)
            if path.is_dir():
                path = path / "index.html"
            if not path.exists():
                broken.append((page.relative_to(DIST), target))
            elif path != page:
                linked.add(path.resolve())

    # Orphans: a page that builds correctly and that nothing links to. Both synthesis
    # essays shipped in this state — they rendered fine, the link checker was happy,
    # and no route reached them. Broken links and unreachable pages are different
    # defects and the checker previously only saw the first.
    entry_pt = (DIST / "index.html").resolve()
    orphans = sorted(
        p.relative_to(DIST)
        for p in pages
        if p.resolve() not in linked
        and p.resolve() != entry_pt
        and p.name != "404.html"
    )

    print(f"pages {len(pages)} | refs {checked} | broken {len(broken)} | "
          f"orphaned {len(orphans)} | unrendered-markdown {len(unrendered)}")

    if unrendered:
        print("\nUNRENDERED MARKDOWN — published as literal text, and in the page's")
        print("<title> and JSON-LD wherever the same field feeds them:")
        for pg, frag in unrendered[:20]:
            print(f"  {pg}  ->  {frag}")
        if len(unrendered) > 20:
            print(f"  … and {len(unrendered) - 20} more")

    if orphans:
        # A warning, not a failure: an unlinked page can be deliberate. It must not be
        # invisible, though.
        print("\nORPHANED — built, but nothing links here:")
        for o in orphans[:20]:
            print(f"  {o}")
        if len(orphans) > 20:
            print(f"  … and {len(orphans) - 20} more")
    if broken:
        print()
        for page, target in broken[:60]:
            print(f"  {page} -> {target}")
        if len(broken) > 60:
            print(f"  … and {len(broken) - 60} more")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
