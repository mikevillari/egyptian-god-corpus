#!/usr/bin/env python3
"""Find entries whose stated gap has already been filled by a source now on disk.

The corpus has five checkers and none of them asked the one question that cost the
most: **has this entry's open thread already been answered?**

Entries record what they need at the time of writing. Sources get archived on a
different schedule, in a different batch, usually for a different entry. Nothing
re-read the old entries against the new library — so `bastet` sat at ◐ partial for
eighteen batches naming three missing things (the Bubastis festival, the temple, the
cat cemeteries), with a source line that said Herodotus was "not yet archived,"
while Herodotus sat in `sources-texts/` containing all three at length. It went
straight to ● full when someone finally looked. That is C388, and it will recur for
as long as the two schedules are independent.

This reports three kinds of staleness, in descending confidence:

  CONTRADICTED  the entry says a source is unarchived / not read / not quoted, and
                that source IS in sources-texts/. Highest confidence: the sentence
                is now factually wrong on its face.
  ANSWERABLE    an open thread names an archived source as the thing that would
                settle it. The material is on disk and nobody has gone to get it.
  NAMED-ONLY    an open thread names an archived author with no "get/read/find"
                verb. Weakest signal; listed last and separately.

Ranked ◐ partial first, because that is where a grade rise is actually available:
a ○ name-only entry with an answered thread gains prose, a ◐ gains a grade.

    python3 scripts/check-stale-threads.py
    python3 scripts/check-stale-threads.py --grade partial
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTRIES = ROOT / "entries"
SRC = ROOT / "sources-texts"
DATA = ROOT / "data" / "entries"

# An archived file is `<author>-<year>-<slug>.txt`. Map the tokens an entry might
# use to name it back to the filename. Both the author alone ("Herodotus") and the
# citation key style ("budge-1901v3") have to resolve, because entries use both.
def archived_index():
    """author -> {files, title_words}.

    A filename is `<author>-<year>-<title-words>.txt`. Matching on the author alone
    is not enough: nine of the eighteen files are Budge's, so "cited by Budge" would
    match all nine and bury every real hit. So:

      * one file for that author  -> the author's name alone identifies it;
      * several files             -> a TITLE word must match too.

    That is what separates a true hit from a false one. `Naville, *Todtenbuch*` has
    one Naville on disk and the word "todtenbuch" in its stem: real. `Maspero, *La
    Mythologie Egyptienne*` has two Masperos on disk, "inscriptions-pyramides" and
    "hymne-au-nil", and shares no title word with either: correctly rejected, because
    that book genuinely is not here.
    """
    idx = {}
    for f in sorted(SRC.glob("*.txt")):
        parts = f.stem.split("-")
        author = parts[0].lower()
        words = {w.lower() for w in parts[1:]
                 if len(w) > 3 and not re.fullmatch(r"\d+", w)}
        idx.setdefault(author, []).append((f.name, words))
    return idx


# "cited by Budge", "quoted by Budge", "after Lanzone" — the source doing the citing
# is not the subject of the sentence, and matching it is how the first run of this
# script produced 76 hits of which almost none were real.
CITED_BY = re.compile(r"\b(cited|quoted|reproduced|reported|given|noted)\s+(by|in|after)\s+\S+",
                      re.I)


def resolve(line, idx):
    """Which archived files does this line actually name as its own subject?"""
    subject = CITED_BY.sub(" ", line)
    hits = []
    for author, files in idx.items():
        if not re.search(rf"\b{re.escape(author)}\b", subject, re.I):
            continue
        if len(files) == 1:
            hits.append(files[0][0])
            continue
        for name, words in files:                       # ambiguous author: need a title word
            if any(re.search(rf"\b{re.escape(w)}\b", subject, re.I) for w in words):
                hits.append(name)
    return sorted(set(hits))


# Phrases that assert a source is NOT available. If one of these sits within a few
# words of an archived source's name, the entry is contradicting the filesystem.
NOT_HERE = re.compile(
    r"not\s+(?:yet\s+)?(?:archived|read|quoted|checked|consulted|seen|available)"
    r"|(?:is|are)\s+not\s+in\s+(?:this|the)\s+archive"
    r"|no[t]?\s+(?:yet\s+)?in\s+sources-texts"
    r"|has\s+not\s+gone\s+to"
    r"|awaiting\s+archiv"
    r"|needs?\s+archiving"
    r"|NEEDS_SOURCE",
    re.I,
)

# Mention is not use. Once an entry has been fixed it says so — "Corrected 2026-07-30:
# the earlier wording declared the whole work absent" — and that sentence contains the
# very phrase this script hunts for. Without this the checker re-reports every entry it
# has already caused to be fixed, forever, and the fix looks like a regression. The
# retelling linter solved the same problem the same way; see its MENTION rule.
CORRECTION = re.compile(r"\*\*Corrected\b|\bCorrected \d{4}-\d{2}-\d{2}|\bpreviously\b"
                        r"|\bearlier wording\b|\bhave been split out\b", re.I)


# The archive stores VOLUMES; this script matches AUTHORS AND TITLES. When an entry says
# "Book III, which is not archived" or "the plate volumes, which are not," it is making a
# true statement about a volume we do not hold, while naming a work we do. Reporting that
# as a contradiction is the script confusing its own granularity for the library's — the
# Naville case (C390, wrong volume of the right work) and the Herodotus case (C392, Book II
# held, Book III wanted) are the same error seen twice.
VOLUME_SCOPED = re.compile(
    r"\bBook\s+[IVXL]+\b|\bvols?\.?\s+[IVXL0-9]+\b|\bvolumes?\b|\bplates?\b"
    r"|\bEinleitung\b|\bintroduction volume\b|\banother part of the history\b",
    re.I,
)


def live_part(line):
    """The clause speaking in the entry's own voice, before any talk about the past."""
    m = CORRECTION.search(line)
    return line[:m.start()] if m else line


def asserts_absent(line):
    """True only if the line says a whole archived work is missing, in its own voice.

    A volume-scoped absence is not a contradiction: the entry knows exactly what it has
    and what it lacks, and is more precise than this script can be.
    """
    live = live_part(line)
    if not NOT_HERE.search(live):
        return False
    return not VOLUME_SCOPED.search(line)


# An open thread that is asking someone to go and get something.
FETCH_VERB = re.compile(
    r"\b(get|read|find|recover|cite|check|consult|search|locate|archive|obtain|verify|test)\b",
    re.I,
)

# A thread the corpus has already closed. The convention is to strike it through and
# append the date and result — "~~Get the Westcar Papyrus~~ — closed 2026-07-29" — so the
# record of what was asked survives next to the answer. That is a finished thread, and
# reporting it as outstanding argues with the entry's own note.
STRUCK = re.compile(r"~~")

# Boilerplate written onto every stub by generate-not-found.py: "Search the Amduat and
# Book of Gates rosters [budge-1905] for this name." It names an archived source and
# carries a fetch verb, so it matches perfectly — and it is not a lead. It is the
# template saying what was ALREADY done before the entry was written as not-found.
#
# Thirty of forty-one hits were these, from ten stubs at three threads each, which is
# how a checker with a true signal still ends up mostly noise: the noise was generated
# and the signal is hand-written, so the noise scales and the signal does not (C459).
BOILERPLATE = re.compile(
    r"^\s*-\s*Search the (Amduat|Book of the Dead|Pyramid|census)\b", re.I)

# Words that mean "a different edition of this author than the one we hold" — a
# thread naming Budge is not answerable just because some Budge is on disk, and
# saying otherwise would bury the real hits in noise.
EDITION_HEDGE = re.compile(
    r"\b(a\s+)?(different|another|numbered|modern|newer|critical)\s+(edition|translation|scan)\b",
    re.I,
)

SECTION = re.compile(r"^##\s+(.+?)\s*$", re.M)


def sections(text):
    out, marks = {}, list(SECTION.finditer(text))
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        out[m.group(1).lower()] = text[m.end():end]
    return out


def grade_of(slug):
    f = DATA / f"{slug}.json"
    if not f.exists():
        return "?"
    return json.loads(f.read_text()).get("grade", "?")


# Grade order for the report: partial first — that is where a rise is available.
ORDER = {"partial": 0, "name-only": 1, "full": 2, "audit": 3, "stub": 4, "duplicate": 5}


def cited_files(text, idx):
    """Every archived file this entry already uses, from anywhere except its threads.

    An open thread that names a source the entry ALREADY cites is not stale — it is
    asking for more of a book already in hand. The stale ones name a source the entry
    has never drawn on. That distinction is the whole signal: without it every thread
    saying "check Budge" on an entry built from Budge is reported, and the real hits
    (a thread naming Herodotus on an entry with no Herodotus) drown.
    """
    secs = sections(text)
    body = "\n".join(v for k, v in secs.items() if k != "open threads")
    used = set()
    for line in body.splitlines():
        if asserts_absent(line):         # "not archived here" is not a citation
            continue
        used.update(resolve(line, idx))
    return used


def scan(idx):
    contradicted, answerable = [], []
    for f in sorted(ENTRIES.glob("*.md")):
        slug, text = f.stem, f.read_text()
        secs = sections(text)
        grade = grade_of(slug)
        used = cited_files(text, idx)

        # CONTRADICTED — a Sources bullet declaring a source unavailable that is on disk.
        for line in secs.get("sources", "").splitlines():
            if not (line.strip() and asserts_absent(line)):
                continue
            # Resolve only the live clause. A line may declare Aelian and Pliny absent
            # (true) and then name Herodotus as split out because he is on disk (also
            # true); matching the whole line reports the entry for a claim it never made.
            hits = resolve(live_part(line), idx)
            if hits:
                contradicted.append((grade, slug, snip(line), hits))

        # ANSWERABLE — a thread asking for a source this entry has never used.
        for line in secs.get("open threads", "").splitlines():
            if not line.strip() or EDITION_HEDGE.search(line):
                continue
            if STRUCK.search(line) or BOILERPLATE.match(line):
                continue
            if not FETCH_VERB.search(line):
                continue
            hits = [h for h in resolve(line, idx) if h not in used]
            if hits:
                answerable.append((grade, slug, snip(line), hits))

    key = lambda r: (ORDER.get(r[0], 9), r[1])
    return sorted(contradicted, key=key), sorted(answerable, key=key)


def snip(line):
    return re.sub(r"\s+", " ", line.strip())[:160]


def show(title, rows, blurb, limit=None):
    print(f"\n{'=' * 74}\n  {title}  ({len(rows)})\n  {blurb}\n{'=' * 74}")
    for grade, slug, snippet, hits in (rows[:limit] if limit else rows):
        print(f"\n  [{grade}] {slug}")
        print(f"      {snippet}")
        print(f"      -> on disk: {', '.join(hits)}")
    if limit and len(rows) > limit:
        print(f"\n  … and {len(rows) - limit} more")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grade", help="restrict to one grade, e.g. partial")
    ap.add_argument("--limit", type=int, default=25)
    a = ap.parse_args()

    if not DATA.exists():
        sys.exit("run scripts/build-json.py first (C153)")

    idx = archived_index()
    contradicted, answerable = scan(idx)
    if a.grade:
        keep = lambda rows: [r for r in rows if r[0] == a.grade]
        contradicted, answerable = keep(contradicted), keep(answerable)

    show("CONTRADICTED", contradicted,
         "the entry says this source is unavailable; it is on disk. Fix these first.")
    show("ANSWERABLE", answerable,
         "an open thread asks for something an archived source may already hold.",
         limit=a.limit)
    print(f"\n{len(contradicted)} contradicted | {len(answerable)} answerable")
    print("Grades: ◐ partial listed first — that is where a grade rise is available.")


if __name__ == "__main__":
    main()
