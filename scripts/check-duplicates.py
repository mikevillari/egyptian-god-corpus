#!/usr/bin/env python3
"""Find census names that are the same deity under two transliterations.

This exists because two of them shipped. `serqet` was written as a full entry that
declared itself a census omission; the census in fact carried her as `serket`, so the
corpus generated a second stub and researched it into a second full entry before the
collision was noticed. Roughly a batch of work went into a page that already existed.
`anuket`/`anqet` was the same failure, caught the same day.

Nothing in the pipeline compared slugs to each other. This does.

Names are reduced to a consonantal skeleton — vowels dropped, the k/q/kh family folded
together — which is how Budge-era transliterations of one Egyptian name differ from each
other. Collisions are *candidates*, not verdicts: Egypt really did have distinct gods
with similar consonants (hapi the Nile flood and hapy the son of Horus are both real).
A human still has to look.

    python3 scripts/check-duplicates.py [--all]
"""
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADJUDICATED = ROOT / "data" / "duplicate-verdicts.json"


# A one- or two-consonant skeleton matches half the pantheon (ba / aby / abu all reduce
# to "b"), so skeleton agreement alone is far too loose. Real transliteration pairs are
# also close as plain strings: serket/serqet differ by one letter, nefertem/nefer-tem by
# a hyphen. Requiring both cuts the noise from 49 candidates to the handful worth
# reading, without losing either pair that actually shipped.
# Was 3, to suppress the noise from one- and two-consonant keys. The string-similarity
# test below now does that job far better, and the floor was actively hiding real pairs:
# `bata`/`ba-ta` reduce to "bt" and stayed invisible while both were queued for research.
MIN_SKELETON = 2
MIN_RATIO = 0.72


def close(a, b):
    x, y = a.replace("-", ""), b.replace("-", "")
    return difflib.SequenceMatcher(None, x, y).ratio() >= MIN_RATIO


def skeleton(slug):
    s = slug.lower().replace("-", "").replace("'", "")
    s = re.sub(r"(kh|tch|ch|q|k)", "k", s)
    s = re.sub(r"[aeiouwy]", "", s)
    return s


def snippet_pairs():
    """Census names whose Wikipedia snippets are near-identical.

    A far stronger duplicate signal than consonants, and it catches what the skeleton
    misses. `satis` and `satet` are one goddess — Greek nominative -s against Egyptian
    feminine -t — but they reduce to "sts" and "stt" and never collide. Their snippets
    are the same article: both begin "Satet, Satit or Satjet...", because Wikipedia
    redirected one to the other and the census stored the requested title rather than the
    resolved one.
    """
    f = ROOT / "data" / "research-priority.json"
    if not f.exists():
        return []
    rows = json.loads(f.read_text())
    rows = rows["entries"] if isinstance(rows, dict) else rows
    snip = {r["slug"]: re.sub(r"\W+", " ", (r.get("snippet") or "")).strip().lower()[:120]
            for r in rows if r.get("snippet")}
    out, items = [], sorted(snip.items())
    for i, (a, sa) in enumerate(items):
        for b, sb in items[i + 1:]:
            if len(sa) > 40 and difflib.SequenceMatcher(None, sa, sb).ratio() >= 0.88:
                out.append((a, b))
    return out


def aka_pairs(entries):
    """A slug that appears in another entry's "Also known as" line is that entry.

    The decisive detector, and the one that should have existed first. `satet.md` says
    "Also known as: Sati (Budge's usual form), **Satis** (Greek)" — so `satis` was always
    a duplicate, stated in plain text on the page. Neither the consonant skeleton
    (sts vs stt) nor the census snippet could see it, the latter because `satet` entered
    the corpus through a group expansion and is not in the census file at all.
    """
    slugs = {e["slug"] for e in entries}
    out = []
    for e in entries:
        p = ROOT / "entries" / f"{e['slug']}.md"
        if not p.exists():
            continue
        head = p.read_text()[:1200]
        m = re.search(r"^\*\*Also known as:\*\*(.+)$", head, re.M)
        if not m:
            continue
        # The line is prose, not a list of names: "Sati (Budge's usual form), Satis
        # (Greek)", or "as transliterated by Budge from the Papyrus of Ani". Harvesting
        # every capitalised word matched the *sources* — 62 candidate pairs, nearly all of
        # them some entry against `ani`, because so many say "Papyrus of Ani". Take only
        # the leading name of each comma-separated clause, drop parentheticals, and skip
        # clauses that are talking about a source rather than naming the deity.
        SOURCEY = re.compile(r"papyrus|budge|petrie|breasted|maspero|plutarch|herodotus"
                             r"|transliterat|trans\.|form of|see |cf\.", re.I)
        names = []
        for clause in re.split(r"[,;\u00b7]", m.group(1)):
            clause = re.sub(r"\([^)]*\)", " ", clause).strip()
            if not clause or SOURCEY.search(clause):
                continue
            lead = re.match(r"\**([A-Za-z\u00c0-\u024f][\w'\u2019-]{2,})", clause)
            if lead:
                names.append(lead.group(1))
        for n in names:
            cand = re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
            if cand and cand != e["slug"] and cand in slugs:
                out.append(tuple(sorted((e["slug"], cand))))
    return sorted(set(out))


def _load_queued():
    """Slugs the triage has flagged as worth researching — i.e. about to cost effort."""
    f = ROOT / "data" / "stub-triage.json"
    if not f.exists():
        return set()
    return {r["slug"] for r in json.loads(f.read_text()).get("entries", [])
            if r.get("verdict") in ("findable", "marginal", "common-word")}


QUEUED = _load_queued()


# Detector 4 — de-hyphenated exact identity.
#
# `hraf-haf` and `hra-f-ha-f` are one assessor (no. 27) and sat in the census as two
# names for weeks. Neither the skeleton test nor string similarity caught them: the
# skeletons differ once the extra hyphens split the tokens, and the surface forms look
# unlike. Removing hyphens makes both `hrafhaf` — an exact match, and the cheapest
# possible check.
#
# Budge hyphenates inconsistently (Ap-uat / Apuat, Ta-Tenen / Tanen, Hra-f-ha-f), so
# this will keep paying. See C345.
def dehyphen_pairs(slugs, resolved=()):
    """Pairs that are identical once hyphens are dropped, EXCLUDING resolved ones.

    First run reported four pairs, of which three were already merged — a ⧉ pointer
    beside its target is the finished state, not a fault. Reporting those as problems is
    the same false-positive pattern as C320's art checker, in a detector written two
    batches later. Verified against the entries before being trusted."""
    from collections import defaultdict
    buckets = defaultdict(list)
    for s in slugs:
        buckets[s.replace("-", "")].append(s)
    out = []
    for v in buckets.values():
        if len(v) < 2:
            continue
        if any(x in resolved for x in v):      # one side already points at the other
            continue
        out.append(sorted(v))
    return out


def main():
    show_all = "--all" in sys.argv
    entries = json.loads((ROOT / "data" / "entries.json").read_text())["entries"]
    verdicts = {}
    if ADJUDICATED.exists():
        verdicts = json.loads(ADJUDICATED.read_text())

    buckets = {}
    for e in entries:
        buckets.setdefault(skeleton(e["slug"]), []).append(e)

    unresolved = []
    for key, group in sorted(buckets.items()):
        if len(group) < 2 or len(key) < MIN_SKELETON:
            continue
        # Report PAIRS, not whole skeleton buckets. Reducing MIN_SKELETON surfaced groups
        # like "nt" = {anat, anet, anit, antywy, iunit, nut, unta, unut, wenty} — nine
        # genuinely distinct gods, flagged as one blob because *some* pair inside it
        # (anet/anit) is similar. Adjudicating a blob is impossible; adjudicating
        # "anet vs anit" is a minute's work.
        slugs_all = [e["slug"] for e in group]
        pairs = [(a, b) for i, a in enumerate(slugs_all) for b in slugs_all[i + 1:]
                 if close(a, b)]
        if not pairs:
            continue
        slugs = sorted(e["slug"] for e in group)
        # Accept a reason after the verdict — "distinct — Ta-ret is Assessor of Maat
        # no. 28" is far more useful six months from now than a bare "distinct", and an
        # exact-match test silently ignored the first verdict written with one.
        if str(verdicts.get("|".join(slugs), "")).startswith("distinct"):
            continue
        # A collision only costs work when more than one side has been researched, or
        # when a researched entry sits beside an unresearched one that will be picked up
        # by the triage. Two untouched stubs can wait.
        # A pair with a pointer in it has already been adjudicated: that is what the
        # pointer means. Do not keep reporting resolved work.
        if any(e.get("grade") == "duplicate" for e in group):
            continue
        # A collision costs work once two sides are researched — but also, and earlier,
        # once two sides are both *queued*. `bata` and `ba-ta` both scored 18 hits on the
        # same Breasted passage while both were still stubs, so waiting for a grade would
        # have stayed silent until after one had been written. Warn while it is cheap.
        byslug = {e["slug"]: e for e in group}
        for a, b in pairs:
            if str(verdicts.get("|".join(sorted((a, b))), "")).startswith("distinct"):
                continue
            ga = byslug[a].get("grade", "stub")
            gb = byslug[b].get("grade", "stub")
            if "duplicate" in (ga, gb):
                continue
            n_graded = sum(1 for g in (ga, gb) if g != "stub")
            n_queued = sum(1 for x in (a, b) if x in QUEUED)
            if not show_all and n_graded == 0 and n_queued < 2:
                continue
            unresolved.append(((a, ga), (b, gb), n_graded, n_queued))

    # Second detector: shared Wikipedia article, inferred from a near-identical snippet.
    grades = {e["slug"]: e.get("grade", "stub") for e in entries}
    for a, b in snippet_pairs():
        key = "|".join(sorted((a, b)))
        if str(verdicts.get(key, "")).startswith("distinct"):
            continue
        ga, gb = grades.get(a, "stub"), grades.get(b, "stub")
        if "duplicate" in (ga, gb) or a not in grades or b not in grades:
            continue
        if any(x[0][0] == a and x[1][0] == b for x in unresolved):
            continue
        unresolved.append(((a, ga), (b, gb), sum(1 for g in (ga, gb) if g != "stub"),
                           sum(1 for x in (a, b) if x in QUEUED)))

    # Third detector: one entry names the other under "Also known as".
    for a, b in aka_pairs(entries):
        key = "|".join(sorted((a, b)))
        if str(verdicts.get(key, "")).startswith("distinct"):
            continue
        ga, gb = grades.get(a, "stub"), grades.get(b, "stub")
        if "duplicate" in (ga, gb):
            continue
        if any(x[0][0] == a and x[1][0] == b for x in unresolved):
            continue
        unresolved.append(((a, ga), (b, gb), sum(1 for g in (ga, gb) if g != "stub"),
                           sum(1 for x in (a, b) if x in QUEUED)))

    print(f"{len(buckets)} skeletons | {len(unresolved)} candidate pair(s) needing a look")
    for (a, ga), (b, gb), n, nq in unresolved:
        flag = ("  <-- BOTH RESEARCHED" if n > 1 else
                "  <-- BOTH QUEUED" if nq > 1 else "")
        print(f"  {a:22} {ga:11}  vs  {b:22} {gb:11}{flag}")
    if unresolved:
        print("\n  Adjudicate each, then record it in data/duplicate-verdicts.json as")
        print('  {"slug-a|slug-b": "distinct"} to stop it reappearing.')
    return 0


if __name__ == "__main__":
    sys.exit(main())
