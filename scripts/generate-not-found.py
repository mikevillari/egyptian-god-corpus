#!/usr/bin/env python3
"""Generate `searched-not-found` entries in bulk from data/stub-triage.json.

A stub can mean two different things: *nobody has looked yet*, or *somebody looked
properly and the sources do not contain this*. The second is worth writing down, because
it turns a dead end into a shopping list. Doing 250 of them by hand is not a good use of
the loop; the search record is regular data and templates cleanly.

WHAT THIS SCRIPT WILL NOT DO
----------------------------
The most valuable line in a hand-written not-found entry is **which specific source would
recover this deity** — for Meretseger, the Deir el-Medina votive stelae; for Medjed, the
Greenfield Papyrus. That line cannot be generated. Guessing it 250 times would
manufacture confident-sounding recommendations for names nobody here knows anything
about, which is precisely the failure this corpus exists to avoid.

So the recovery line is emitted **only** where the census metadata supports a defensible
route (the snippet names a temple, a papyrus, a period, a foreign origin). Otherwise the
entry says plainly that no specific source has been identified and puts it on the open
threads. An honest blank beats a fluent guess.

    python3 scripts/generate-not-found.py [--write] [--limit N]
    python3 scripts/generate-not-found.py --refresh-notices [--write]
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTRIES = ROOT / "entries"
TRIAGE = ROOT / "data" / "stub-triage.json"
TODAY = date.today().isoformat()

# Routing table: a phrase in the census snippet -> the source class that would recover
# the name. Every route names a real, identifiable body of material. Where nothing
# matches, the entry says so instead of inventing one.
ROUTES = [
    (r"\bBook of Gates\b", "the full **Book of Gates**, in a modern edition. Budge's 1905 volumes are archived but abridged, and the gate and division rosters are exactly what they omit"),
    (r"\bAm-?Duat\b|\bAmduat\b", "the complete **Amduat** roster. Budge's *Book of Am-Tuat* is archived; a modern edition with the full hour-by-hour name lists would settle this"),
    (r"\bBook of the Dead\b", "a **collated Book of the Dead** — Naville's *Das aegyptische Todtenbuch*, which sets multiple papyri side by side"),
    (r"\bPyramid Texts?\b", "**Sethe, *Die altägyptischen Pyramidentexte***, the standard edition. Budge's god-list cites Pyramid Text loci but does not reproduce them"),
    (r"\bCoffin Texts?\b", "**de Buck, *The Egyptian Coffin Texts***. No Coffin Text material is archived here at all, and it is the largest single gap in this reference"),
    (r"\bEsna\b", "the **Esna temple inscriptions**, already the highest-value outstanding fetch — they would close several entries at once"),
    (r"\bDendera\b", "the **Dendera** temple publications (Mariette, *Dendérah*)"),
    (r"\bEdfu\b", "the **Edfu** temple texts, published by Chassinat"),
    (r"\bPhilae\b", "the **Philae** temple inscriptions"),
    (r"\bDeir el-?Medina\b|\bworkmen'?s village\b", "the **Deir el-Medina** votive stelae and ostraca — personal-piety material not systematically excavated until the 1920s, two decades after Budge wrote"),
    (r"\bCanaanite\b|\bSemitic\b|\bLevant\b|\bSyria\b|\bPhoenician\b|\bUgarit", "the **Semitic-in-Egypt corpus** — imported deities are documented on stelae rather than in temple theology; **BM stele No. 191** is the outstanding fetch"),
    (r"\bNubian?\b|\bKush", "the **Nubian** material — Meroitic and Napatan publications, none of which is archived here"),
    (r"\bGreek\b|\bGraeco|\bPtolemaic\b|\bRoman\b|\bHellenis", "the **Graeco-Egyptian** sources — Plutarch's *De Iside*, the Greek magical papyri, and Ptolemaic temple dedications"),
    (r"\bdemotic\b", "the **Demotic** corpus, entirely absent from this archive"),
    (r"\bpredynastic\b|\bEarly Dynastic\b|\bArchaic\b", "**early-dynastic excavation reports** — Petrie's and Quibell's site publications, where predynastic and archaic cult evidence lives"),
    (r"\bnome\b|\blocal (?:god|deity|cult)\b", "a **nome-by-nome survey** with temple publications for the relevant district; local gods rarely reach the general handbooks"),
]

# Some census names are not gods. Three of the 250 are Old Kingdom officials —
# Ptahhotep, Djedefhor, Kagemni — and they are not census errors: they are the famous
# sages of Egyptian literary tradition, men who received veneration after death in the
# way Imhotep did. A deity roster has no slot for that, and writing "searched, not found"
# over them would file a real Egyptian category as a failed lookup.
NOT_DEITY = re.compile(
    r"\bwas an? (?:vizier|official|scribe|king|pharaoh|queen|physician|architect|"
    r"priest|noble|prince|princess|general|governor|chancellor|treasurer|steward|"
    r"ruler|sage|author|writer)\b"
    r"|\bis a (?:village|town|city|modern|genus|crater|film|band|novel)\b"
    r"|\bwas a (?:city|town|site|necropolis|nome|region|dynasty)\b", re.I)

FALLBACK = ("**No specific recovery source has been identified.** The census description "
            "is not detailed enough to route this name to a body of material, and "
            "guessing one would be worse than leaving it open. The general answer is "
            "**Leitz, *Lexikon der ägyptischen Götter und Götterbezeichnungen*** — it "
            "indexes divine names and epithets on a scale nothing else approaches, and "
            "it is the correct first stop for any name this thin.")


def route(snippet):
    for rx, source in ROUTES:
        if re.search(rx, snippet or "", re.I):
            return source, True
    return FALLBACK, False


MARKER = "<!-- generated: do not hand-edit; see scripts/generate-not-found.py -->"
SEARCH_LIMITS = """**Result.** This search did not establish a divine identity under the spellings tested.

## Limits of the search

The date and list above describe this particular search. Other spellings, readings of
the original signs or sources added later may change the result."""
RECHECK = "Repeat the search when a new source or a better spelling becomes available."
NO_ATTESTATION = "No attestation confirmed by this search."


def refresh_notices(write):
    """Repair only the obsolete template phrases. Keep dates, leads and later notes."""
    updated = 0
    for path in sorted(ENTRIES.glob("*.md")):
        original = path.read_text()
        if not original.startswith(MARKER) or "**Status:** ☐ stub" not in original[:500]:
            continue
        text = original.replace("""**Result: no occurrence in any archived source.**

## Why this is recorded rather than left blank

A stub can mean *nobody has looked yet*, or *somebody looked properly and the
sources do not contain this*. This is the second kind, and the difference matters:
one is a gap in the work, the other is a gap in the library.

Nothing here says this deity is unattested. It says the material is **not in the
eight books this reference has read**, and names what to read next.""", SEARCH_LIMITS)
        text = text.replace(
            "Re-run `scripts/triage-stubs.py` after any new source is archived; "
            "this verdict is only as good as the eight books behind it.", RECHECK)
        text = text.replace("**None.** No attestation was found in any archived source.",
                            NO_ATTESTATION)
        if text != original:
            if write:
                path.write_text(text)
            updated += 1
    print(f"{'Updated' if write else 'Would update'} {updated} generated search notices")
    return 0


def main():
    write = "--write" in sys.argv
    if "--refresh-notices" in sys.argv:
        return refresh_notices(write)
    limit = None
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])

    triage = json.loads(TRIAGE.read_text())
    prio = json.loads((ROOT / "data" / "research-priority.json").read_text())
    prows = prio["entries"] if isinstance(prio, dict) else prio
    census = {r["slug"]: r for r in prows}
    searched = triage["searched"]

    absent = [r for r in triage["entries"] if r["verdict"] == "absent"]
    if limit:
        absent = absent[:limit]

    written = skipped = routed = 0
    for r in absent:
        path = ENTRIES / f"{r['slug']}.md"
        # Do-not-clobber: never overwrite anything that has been researched or that a
        # human has touched. Only the generated stub template is replaceable.
        if path.exists():
            head = path.read_text()[:500]
            # A search chip alone does not establish provenance. Handwritten
            # cases and other generators may also carry it.
            if not head.startswith(MARKER) or "**Status:** ☐ stub" not in head:
                skipped += 1
                continue

        meta = census.get(r["slug"], {})
        name = r.get("name") or r["slug"]
        snippet = (meta.get("snippet") or "").strip()
        recovery, was_routed = route(snippet)
        routed += was_routed

        terms = sorted(set(
            [t for t in (r.get("snippet_alts") or [])] + [name]))
        term_line = ", ".join(f"**{t}**" for t in terms[:8])
        desc = snippet if snippet else "no description was carried with the name."

        if NOT_DEITY.search(snippet):
            body = f"""<!-- generated: do not hand-edit; see scripts/generate-not-found.py -->
# {name} — a mortal, venerated

**Status:** ⚠ audit (2026-07-29) · **Verdict:** not a deity · **Chips:** census-category-error
**Related:** [master index](../01-MASTER-INDEX.md) · [imhotep](imhotep.md)

## Why this entry exists

The census carries this name, and the census is a list of **deities**. This is not one.

> {desc}

A human being — an official of the Old Kingdom, not a god.

## But not simply a census error

The interesting thing is that names of this kind clustered rather than appearing at
random. **Ptahhotep, Djedefhor and Kagemni** all reached the roster the same way, and
all three belong to one recognisable group: the **sages of Egyptian literary
tradition**, remembered by name for well over a thousand years after their deaths and
in some cases receiving offerings.

Egypt did occasionally promote a mortal. [Imhotep](imhotep.md) is the celebrated case —
an architect who ended up a god of medicine with temples of his own. The sages sit
somewhere short of that: venerated, invoked, quoted as authorities, but not obviously
worshipped.

So the aggregate list was not simply wrong. It was **flattening a real distinction** —
between a god, a deified mortal, and a revered ancestor — that Egyptian practice kept
blurry and that a flat roster of names cannot express at all.

That is worth recording rather than deleting, because it is a fact about how this
corpus's own source material is built.

## What was searched

The whole archive was searched on **{TODAY}** across {len(searched)} sources.
**No occurrence.** Which is expected: these are literary and funerary figures, and the
archived material is theology and underworld books.

---

## Primary attestations

**None**, and none sought — the name was investigated to determine what it is, not to
establish a cult.

## Sources

- `[wp-list-egyptian-deities]` — English Wikipedia, *List of Egyptian deities*. Aggregate list; **the origin of the category error recorded here.**

## Open threads

- Establish whether this figure received actual **cult** — offerings, a shrine, a priesthood — or only literary reverence. The distinction is the whole question, and nothing archived here can answer it.
- Read the **Papyrus Chester Beatty IV** passage naming the sages ("Is there another like Hordjedef?"), which is the locus classicus for their reputation.
- Compare with [imhotep](imhotep.md), the one case where the promotion to god is not in doubt.
- Decide the corpus policy: should venerated mortals be carried at all, and if so, marked how? Currently ⚠ audit, which is a holding position rather than an answer.

## Art notes

- **Hold.** This is a historical person with no divine iconography.
"""
            if write:
                path.write_text(body)
            written += 1
            continue

        body = f"""<!-- generated: do not hand-edit; see scripts/generate-not-found.py -->
# {name} — searched, not found

**Status:** ☐ stub ({TODAY}) · **Chips:** searched-not-found
**Related:** [master index](../01-MASTER-INDEX.md)

## What the census claims

> {desc}

## What was searched, and what was found

The whole archive was searched on **{TODAY}** — {len(searched)} sources:
{", ".join("`" + re.sub(r"(-ocr)?\.txt$", "", s) + "`" for s in searched)}.

Terms tried: {term_line}, together with generated Budge-era spelling variants
(consonant substitutions, leading- and trailing-vowel shifts) and a
hyphen-insensitive pass, since Budge writes names like *Ap-uat* and *Khenti-Amenti*
that a plain word match would miss.

{SEARCH_LIMITS}

## What would recover it

{recovery}

---

## Primary attestations

{NO_ATTESTATION}

## Sources

- Searched but not matched: all {len(searched)} archived sources listed above.
- `[wp-list-egyptian-deities]` — English Wikipedia, *List of Egyptian deities*. Aggregate list; census use only, never evidence of attestation.

## Open threads

- Obtain the source named above and search it directly.
- Establish the Egyptological transliteration and the earliest attested period.
- Determine whether this is an independent deity, an epithet, or a title — a large fraction of thin census names turn out to be one of the latter two.
- {RECHECK}

## Art notes

- **Hold the slot.** Nothing is known about this figure's appearance. Drawing one would be inventing evidence.
"""
        if write:
            path.write_text(body)
        written += 1

    verb = "wrote" if write else "would write"
    print(f"{verb} {written} searched-not-found entries "
          f"({routed} with a specific recovery source, {written - routed} fallback)")
    if skipped:
        print(f"  skipped {skipped} — already researched or hand-edited")
    if not write:
        print("  dry run; pass --write to apply")
    return 0


if __name__ == "__main__":
    sys.exit(main())
