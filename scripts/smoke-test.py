#!/usr/bin/env python3
"""End-to-end smoke test of the BUILT site. Run after site/build.py.

The eight checkers each answer one question well: do links resolve, do pages have
inbound links, do art targets exist, are retellings formatted, are there duplicate
skeletons, are source pages well-formed, are threads stale, are assets present.

None of them opens a built page and asks "would a visitor find this acceptable?"
C452 is what that gap looks like in practice — fifteen pages published raw markdown
in their titles and JSON-LD, at 0 broken and 0 orphaned, because a markdown link is
not an href and no checker read the visible text.

This walks every built page and tests the things a reader or a search engine sees:

  TITLE       non-empty <title>, and no two pages sharing one
  META        non-empty meta description, within a sane length
  JSONLD      the schema.org block parses as JSON
  PLACEHOLDER no TODO / FIXME / lorem / NEEDS_SOURCE / literal None / undefined
  MOJIBAKE    no UTF-8-decoded-as-latin1 artifacts (Ã©, â€™) from the OCR pipeline
  IMG         every local <img src> exists on disk
  NOINDEX     robots meta, robots.txt and sitemap agree with build.py's NOINDEX
  EMPTY       no page with almost no body text

Exit code is non-zero if any FAIL fires. WARN never fails the run.

    python3 scripts/smoke-test.py
    python3 scripts/smoke-test.py --verbose
"""
import html as htmlmod
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "site" / "dist.nosync"
BUILD = ROOT / "site" / "build.py"
VERBOSE = "--verbose" in sys.argv or "-v" in sys.argv

TITLE = re.compile(r"<title[^>]*>(.*?)</title>", re.S | re.I)
META = re.compile(r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']', re.S | re.I)
ROBOTS = re.compile(r'<meta\s+name=["\']robots["\']\s+content=["\']([^"\']*)["\']', re.I)
LDJSON = re.compile(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', re.S | re.I)
IMG = re.compile(r'<img[^>]+src=["\']([^"\']+)["\']', re.I)
TAGS = re.compile(r"<(?:script|style)\b.*?</(?:script|style)>", re.S | re.I)
# A marker inside <code> is being NAMED, not leaked. The corpus's method pages discuss
# `NEEDS_SOURCE` and `NO_ROSTER` as its own vocabulary — that is the site explaining
# itself to a reader, and it is correct. Outside <code>, the same string is a template
# that escaped. Mention is not use (C391); stripping code spans is what tells them apart.
CODE = re.compile(r"<code\b.*?</code>", re.S | re.I)

# Strings that should never reach a reader, matched case-insensitively in body text.
PLACEHOLDER = re.compile(
    r"\bTODO\b|\bFIXME\b|lorem ipsum|NEEDS_SOURCE|\{\{|\}\}", re.I)

# A leaked Python/JS value is a different problem and needs a different rule. The first
# version of this script matched /\bNone\b/i in visible text and reported 211 of 673
# pages, every one of them the ordinary English word "none" — "no cult, none stated" is
# exactly how this corpus writes a negative result. C391 again, on a checker written the
# same afternoon it was cited.
#
# So: look for these only where prose does not belong — the <title>, the meta
# description and the JSON-LD. A literal None in a structured field is always a bug;
# in a sentence it is usually just English.
NULL_LEAK = re.compile(r"\bNone\b|\bundefined\b|\bNaN\b|\bnull\b")
# Classic UTF-8 read as latin-1. The corpus is built from OCR of scanned books and
# this is the failure that survives a build without anything erroring.
MOJIBAKE = re.compile(r"Ã[\x80-\xbf©¨«»¡]|â€™|â€œ|â€\x9d|Â[\xa0-\xbf]")


def visible(h, drop_code=False):
    h = TAGS.sub(" ", h)
    if drop_code:
        h = CODE.sub(" ", h)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))


def noindex_setting():
    m = re.search(r"^NOINDEX\s*=\s*(True|False)", BUILD.read_text(), re.M)
    return m.group(1) == "True" if m else None


def main():
    if not DIST.exists():
        sys.exit(f"no build at {DIST.relative_to(ROOT)} — run site/build.py first")

    pages = sorted(DIST.rglob("*.html"))
    fails, warns = [], []
    titles = defaultdict(list)

    def fail(page, kind, detail):
        fails.append((kind, page, detail))

    def warn(page, kind, detail):
        warns.append((kind, page, detail))

    want_noindex = noindex_setting()

    for p in pages:
        rel = p.relative_to(DIST)
        h = p.read_text(errors="ignore")
        vis = visible(h)

        t = TITLE.search(h)
        title = htmlmod.unescape(t.group(1)).strip() if t else ""
        if not title:
            fail(rel, "TITLE", "missing or empty <title>")
        else:
            titles[title].append(rel)

        m = META.search(h)
        desc = htmlmod.unescape(m.group(1)).strip() if m else ""
        if not desc:
            fail(rel, "META", "missing or empty meta description")
        elif len(desc) > 320:
            warn(rel, "META", f"description {len(desc)} chars (long)")

        for block in LDJSON.findall(h):
            try:
                json.loads(block)
            except Exception as e:
                fail(rel, "JSONLD", f"does not parse: {e}")

        for mm in PLACEHOLDER.finditer(visible(h, drop_code=True)):
            fail(rel, "PLACEHOLDER", f"{mm.group(0)!r} in visible text")
            break
        # Structured fields only — see the NULL_LEAK comment above.
        for label, field in (("title", title), ("meta", desc),
                             ("json-ld", " ".join(LDJSON.findall(h)))):
            mm = NULL_LEAK.search(field or "")
            if mm:
                fail(rel, "NULLLEAK", f"{mm.group(0)!r} in {label}")
        if MOJIBAKE.search(h):
            fail(rel, "MOJIBAKE", repr(MOJIBAKE.search(h).group(0)))

        for src in IMG.findall(h):
            if src.startswith(("http://", "https://", "data:", "//")):
                continue
            target = (DIST / src.lstrip("/")).resolve()
            if not target.exists():
                fail(rel, "IMG", f"missing file: {src}")

        if want_noindex is not None:
            r = ROBOTS.search(h)
            has = bool(r and "noindex" in r.group(1).lower())
            if want_noindex and not has:
                fail(rel, "NOINDEX", "NOINDEX=True but page has no noindex robots meta")
            if not want_noindex and has:
                fail(rel, "NOINDEX", "NOINDEX=False but page still carries noindex")

        if len(vis.split()) < 40:
            warn(rel, "EMPTY", f"only {len(vis.split())} visible words")

    for title, where in titles.items():
        if len(where) > 1:
            warn(where[0], "TITLE", f"{len(where)} pages share the title {title!r}")

    # robots.txt / sitemap.xml must agree with the same switch.
    robots_txt = DIST / "robots.txt"
    sitemap = DIST / "sitemap.xml"
    if want_noindex:
        if robots_txt.exists() and "Disallow: /" not in robots_txt.read_text():
            fail(Path("robots.txt"), "NOINDEX", "NOINDEX=True but robots.txt does not disallow")
        if sitemap.exists() and sitemap.stat().st_size > 0:
            warn(Path("sitemap.xml"), "NOINDEX", "sitemap present while NOINDEX=True")
    else:
        if not sitemap.exists():
            fail(Path("sitemap.xml"), "NOINDEX", "NOINDEX=False but no sitemap.xml")

    by_kind = Counter(k for k, _, _ in fails)
    print(f"smoke test — {len(pages)} built pages")
    print(f"  FAIL {len(fails)}   WARN {len(warns)}")
    if by_kind:
        print("  " + ", ".join(f"{k}:{n}" for k, n in by_kind.most_common()))

    def show(rows, label, limit):
        if not rows:
            return
        print(f"\n{label}")
        for kind, page, detail in rows[:limit]:
            print(f"  [{kind:11}] {page}  —  {detail}")
        if len(rows) > limit:
            print(f"  … and {len(rows) - limit} more")

    show(fails, "FAILURES", 40 if VERBOSE else 15)
    show(warns, "WARNINGS", 40 if VERBOSE else 10)

    if not fails:
        print("\nNo failures. The built site is clean on every check above.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
