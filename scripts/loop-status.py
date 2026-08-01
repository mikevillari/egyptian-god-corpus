#!/usr/bin/env python3
"""One command that says exactly how much of the corpus is left.

The research loop used to carry its own state in the wake-up prompt, which meant
the prompt grew every batch and drifted from reality. This computes the state
instead, so an iteration can start by running one command and know where it is.

It also computes the loop's stop condition, which is otherwise a judgement call:
the loop is COMPLETE when no census group is expandable and no stub of any tier
remains — every name either researched or written up as searched-not-found.

Usage:  python3 scripts/loop-status.py [--verbose]
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERBOSE = "--verbose" in sys.argv or "-v" in sys.argv

# Census groups with no recoverable roster in the archived sources. Populated by
# the group audit as it proceeds, so the audit is never repeated. Add a group
# here ONLY after actually searching sources-texts/ for its members — the point
# of the list is to record negative results, not to excuse skipping work.
# Census groups whose roster IS recoverable, but not from anything archived here.
# Distinct from NO_ROSTER: these are blocked on fetching a public-domain source, not
# on the material not existing. They count as outstanding work, not as done.
NEEDS_SOURCE = {
    # Not a census group, but the same kind of block, and tracked the same way so it
    # cannot quietly become "no such doctrine".
    "The Memphite Theology (Shabaka Stone) \u2014 for sia.md and hu.md": (
        "States creation as conception in the heart and utterance by the tongue, i.e. "
        "Sia and Hu as doctrine rather than as a pairing. Largest nameable gap on two "
        "\u25cf full entries. TRIED 2026-07-29: archive.org identifier "
        "'ancientrecordsof04brea' (Breasted, Ancient Records of Egypt vol. 4) is "
        "MIS-CATALOGUED \u2014 the djvu.txt it serves is Caroline Pichler's collected "
        "works in German (1820), not Breasted at all. NEXT: try "
        "'ancientrecordsof03brea_0' or the 'ancient-records-of-egypt-...' identifiers, "
        "and VERIFY CONTENT BEFORE ARCHIVING. Breasted also published 'The Philosophy "
        "of a Memphite Priest' (1901) separately."
    ),
}

NO_ROSTER = {
    "The Hemsut": (
        "searched 2026-07-29 for Hemsut / Hemuset / Hemset / Hemsu across all five "
        "archived sources: zero hits. Budge 1904 does not treat them. They are a "
        "Memphite ka-related group; recoverable material would need the Memphite "
        "theology texts, which are not archived here."
    ),
    "The Shebtiu": (
        "searched 2026-07-29 for Shebtiu / Sheb: zero hits. They are creator gods of "
        "the Edfu cosmogony, and Budge 1904 covers Edfu only as the cult site of "
        "Horus of Behutet. Recoverable only from the Edfu Building Texts, which are "
        "not archived here and are largely post-1904 publications."
    ),
}


def slugify(name: str) -> str:
    s = name.lower()
    s = re.sub(r"^the\s+", "the-", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def load(name):
    p = ROOT / "data" / name
    return json.loads(p.read_text()) if p.exists() else None


# Group pages built by a renderer in site/build.py instead of from a markdown file.
# Their absence from pages/ is correct, not missing work.
RENDERED = {"the-assessors-of-maat", "the-twelve-hours"}


def group_state():
    census = load("master-index.json") or {"groups": []}
    rows = []
    for g in census.get("groups", []):
        name = g["name"]
        slug = slugify(name)
        page = ROOT / "pages" / f"{slug}.md"
        # The two pre-existing group pages predate the naming convention.
        # Census group name -> the page that expanded it. Needed wherever the
        # page covers several census groups at once (three of the eleventh-division
        # companies stand in one register and are only legible together), or
        # where the page slug differs from a slugified group name.
        legacy = {# The census calls them the Cavern deities; the source (BD ch. CLXVIII)
                  # calls them the gods of the Qererts, and the page is named for the
                  # source. That is the right way round, and this is what the map is for.
                  "The Cavern deities of the underworld": "the-gods-of-the-qererts",
                  "The Assessors of Maat": "the-assessors-of-maat",
                  "The Ogdoad": "the-ogdoad-of-hermopolis",
                  "The Setheniu-Tep": "the-companies-of-the-eleventh-division",
                  "The Khnemiu": "the-companies-of-the-eleventh-division",
                  "The Renniu": "the-companies-of-the-eleventh-division",
                  "The Ikhemu-sek": "the-akhemu-seku",
                  "The Her-Hequi": "the-her-hequi",
                  "The Gate deities of the underworld": "the-gate-deities-of-the-underworld",
                  "The Horus of the day deities": "the-hours-of-the-day-and-night",
                  "The Horus of the night deities": "the-hours-of-the-day-and-night"}
        if name in legacy:
            page = ROOT / "pages" / f"{legacy[name]}.md"
        # Two pages are rendered from data by build.py rather than from markdown —
        # render_assessors() and render_hours() do per-hour depth gradients, art
        # layering and jump navigation that markdown cannot express. Their .md files
        # were retired on 2026-07-30 precisely because they were NOT the source and
        # were drifting from the live page. Testing for the markdown therefore reports
        # a fully expanded group as TODO, which is how deleting the right file looked
        # like losing a group's worth of work (C451).
        if legacy.get(name, slug) in RENDERED or page.exists():
            state = "expanded"
        elif name in NO_ROSTER:
            state = "no roster"
        elif name in NEEDS_SOURCE:
            state = "needs source"
        else:
            state = "TODO"
        rows.append((name, state, g.get("description", "")[:90]))
    return rows


def main():
    entries = (load("entries.json") or {"entries": []})["entries"]
    grades = {}
    for e in entries:
        grades[e.get("grade", "stub")] = grades.get(e.get("grade", "stub"), 0) + 1

    prio = load("research-priority.json") or {}
    prows = prio.get("entries", prio if isinstance(prio, list) else [])
    # research-priority.json is the census-derived work list and never shrinks: a name
    # stays in it after the entry is written. Counting it raw froze "moderate" at 44 while
    # the stub grade fell 411 -> 408, which meant the stop condition below could never
    # fire. Only rows whose entry is *still* a stub are outstanding work.
    # "Outstanding" means nobody has looked yet. A name written up as
    # `searched-not-found` HAS been looked at — the entry records the terms searched, the
    # sources searched against, the date, and what would recover it. It stays graded ☐
    # because nothing is attested, but it is finished work and must not count as a todo.
    #
    # This file's own docstring has always said the loop completes when "every name
    # [is] either researched or written up as searched-not-found", but the counter only
    # ever tested the grade. Writing the 228 absent stubs up would therefore have moved
    # the stop condition by exactly zero while appearing to clear them. Caught in batch
    # 81 by checking a sample of three before running the full set. See C357.
    unresearched = {e["slug"] for e in entries
                    if e.get("grade", "stub") == "stub"
                    and "searched-not-found" not in (e.get("chips") or [])}
    tiers = {}
    for r in prows:
        if r.get("slug") not in unresearched:
            continue
        t = r.get("tier", "?").split(" —")[0]
        tiers[t] = tiers.get(t, 0) + 1

    groups = group_state()
    todo_groups = [g for g in groups if g[1] == "TODO"]
    done_groups = [g for g in groups if g[1] == "expanded"]
    noroster = [g for g in groups if g[1] == "no roster"]
    needsrc = [g for g in groups if g[1] == "needs source"]

    # Scope widened 2026-07-29 on Michael's call. The loop previously stopped once the
    # substantial and moderate tiers were clear, on the assumption that the thin and
    # no-article tiers held nothing findable. A sweep of all 395 remaining stubs against
    # the archive refuted that: **87 findable and 50 marginal** sit outside the old
    # scope. Completion now means every stub has been either researched or recorded as
    # searched-not-found.
    researchable = sum(tiers.get(k, 0) for k in
                       ("substantial", "moderate", "thin", "no article", "mislinked"))

    print("=" * 66)
    print("  EGYPTIAN GOD CORPUS — loop status")
    print("=" * 66)
    # Michael asked (2026-07-30) for the remaining count up front, every batch, so he can
    # see progress at a glance without reading the whole report. It is the first thing
    # printed and the first line of every batch summary. See C359.
    _left = sum(tiers.get(k, 0) for k in
                ("substantial", "moderate", "thin", "no article", "mislinked"))
    _blocked = len([g for g in group_state() if g[1] == "needs source"])
    _togo = len([g for g in group_state() if g[1] == "TODO"])
    if _left or _blocked or _togo:
        print(f"\n  >>> {_left} STUBS TO COMPLETE"
              + (f" · {_togo} group(s) to expand" if _togo else "")
              + (f" · {_blocked} blocked on a source" if _blocked else ""))
    else:
        print("\n  >>> 0 STUBS TO COMPLETE — the corpus is done")
    print(f"\nentries {len(entries)}")
    for k in ("full", "partial", "name-only", "audit", "stub"):
        if k in grades:
            print(f"  {k:11} {grades[k]:>4}")

    print(f"\ncensus groups: {len(done_groups)} expanded · {len(todo_groups)} to do"
          + (f" · {len(noroster)} no roster" if noroster else "")
          + (f" · {len(needsrc)} needs source" if needsrc else ""))
    for name, state, desc in groups:
        mark = {"expanded": "[x]", "TODO": "[ ]", "no roster": "[-]",
                "needs source": "[~]"}[state]
        print(f"  {mark} {name}")
        if VERBOSE and state == "TODO":
            print(f"        {desc}")

    print(f"\nstub tiers:")
    dupes = sum(1 for e in entries if e.get("grade") == "duplicate")
    if dupes:
        print(f"  duplicate    {dupes:>3}  (pointer pages; not outstanding work)")
    for k in ("substantial", "moderate", "thin", "no article", "mislinked"):
        if k in tiers:
            print(f"  {k:12} {tiers[k]:>4}")

    # link integrity, if a build exists
    links = ROOT / "scripts" / "check-links.py"
    if links.exists() and (ROOT / "site" / "dist.nosync").exists():
        out = subprocess.run([sys.executable, str(links)], capture_output=True, text=True)
        print(f"\n{out.stdout.strip().splitlines()[0]}")
        if out.returncode:
            print("  !! BROKEN LINKS — fix before continuing")

    print("\n" + "-" * 66)
    if todo_groups or needsrc or researchable:
        print("  NOT COMPLETE")
        print(f"    {len(todo_groups)} group(s) to expand, "
              f"{len(needsrc)} blocked on fetching a source, "
              f"{researchable} stub(s) outstanding across all tiers")
        for name, _s, _d in needsrc:
            print(f"    [~] {name} \u2014 see NEEDS_SOURCE in this script")
        if todo_groups:
            print(f"    next group: {todo_groups[0][0]}")
        print("\n  Groups first — a group expansion yields several entries plus a")
        print("  page from one source section; a stub yields one entry.")
    else:
        print("  COMPLETE — every group expanded, every stub researched or "
              "recorded as searched-not-found.")
        print("  Stop the loop (ScheduleWakeup stop: true) and report.")
    print("-" * 66)
    return 0


if __name__ == "__main__":
    sys.exit(main())
