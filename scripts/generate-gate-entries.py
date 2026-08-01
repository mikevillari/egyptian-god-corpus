#!/usr/bin/env python3
"""Generate entries for the guardians of the seven Arits, from data/arits.json.

Twenty-one gods, each with a name, an office (doorkeeper / watcher / herald), a
gateway number and an animal head. Eight also carry a translated meaning from
Budge's footnotes.

They are generated rather than hand-written because the evidence for each is
identical in shape and differs only in those four facts — writing twenty-one essays
from one table would mean inventing twenty-one characters. The shared argument lives
on pages/the-gate-deities-of-the-underworld.md.

Same guard as generate-entries.py: never overwrite an entry graded above what this
script produces.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "arits.json"
ENTRIES = ROOT / "entries"
GENERATED = "<!-- generated: do not hand-edit; see scripts/generate-gate-entries.py -->"

# Budge's footnote translations, transcribed from the scan by eye: the footnotes
# carry hieroglyphic variants the OCR destroys, so they cannot be extracted. This is
# the only hand-entered data in the pipeline and is listed here to stay auditable.
GLOSSES = {
    "Sekhet-hra-asht-aru": "Reversed of face: of many forms",
    "Ha-kheru": "The voice that travelleth (var. The high-voiced)",
    "Qeq-hauau-ent-pehui": "Eater of his own filth",
    "Se-res-hrd": "Making to lift up his face",
    "Aaa": "Great One",
    "Khesef-hra-asht-kheru": "Repulsing the face, great of speech",
    "Khesef-A^": "Repulser of the crocodile",
    "Ankh-f-em-fent": "He liveth upon worms",
}

OFFICE_NOTE = {
    "doorkeeper": "opens the gate",
    "watcher": "observes who approaches",
    "herald": "announces the arrival",
}

ORDINAL_WORD = {1: "first", 2: "second", 3: "third", 4: "fourth",
                5: "fifth", 6: "sixth", 7: "seventh"}


def slugify(name):
    s = name.lower().replace("^", "")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def writable(path):
    """Only create, or refresh what this script itself wrote."""
    if not path.exists():
        return True
    return GENERATED in path.read_text()


def render(name, office, arit, head, gloss, suspect, siblings):
    grade = "◐ partial" if gloss else "○ name-only"
    ordw = ORDINAL_WORD[arit]
    others = " · ".join("[%s](%s.md)" % (n, slugify(n)) for n in siblings if n != name)

    caret = ""
    if suspect:
        caret = ("\n**Note on the name.** The caret marks a character the scan does not "
                 "resolve. The name is recorded exactly as it comes out of the source and is "
                 "flagged `requires_verification` in `data/arits.json`; it has **not** been "
                 "silently corrected to a plausible reading.\n")

    gloss_line = '\n**Budge translates the name:** "%s"\n' % gloss if gloss else ""
    gloss_section = ""
    if gloss:
        gloss_section = (
            '\n**What the name says.** Budge’s footnote gives it as "**%s**" — a '
            "translation, not a transliteration, and therefore the softer half of the "
            "evidence. The name itself is secure; the meaning is his reading of it.\n" % gloss)

    gloss_row = ('| `[budge-1895]` | same chapter, footnote | the name glossed "%s" |\n' % gloss) if gloss else ""
    caret_thread = ("- **Resolve the unreadable character in the name** against the scan or a "
                    "modern edition.\n") if suspect else ""

    return """%(gen)s
# %(name)s — %(office)s of the %(ordw)s Arit

**Status:** %(grade)s (2026-07-29) · **Badge:** New Kingdom · **Chips:** attested-in-roster · not-on-census
**Also known as:** as transliterated by Budge from the Papyrus of Ani
**Domains:** guarding the %(ordw)s of the seven Arits on the road to Osiris — as **%(office)s**, the officer who %(note)s
**Cult centres:** none — a being of the Duat, known from one chapter
**Iconography:** a god with the head of a **%(head)s**, seated at the entrance of the %(ordw)s Arit
**Related:** %(others)s
**Group:** [the Gate Deities of the Underworld](../pages/the-gate-deities-of-the-underworld.md)
%(caret)s%(gloss_line)s
## Overview

%(name)s is one of three officers stationed at the **%(ordw)s Arit** — the %(ordw)s of
seven halls the dead must pass to reach Osiris.

Every Arit has the same establishment: a **doorkeeper**, a **watcher** and a
**herald**. %(name)s holds the post of %(office)s.

## Attestation history

**Book of the Dead, chapter CXLVII**, in the Papyrus of Ani. The formula is identical
at every gate: "The name of the doorkeeper is ——; the name of the watcher is
——; the name of the herald is ——" [budge-1895].

The vignette shows the three guardians seated at the entrance, animal-headed. At this
gate this officer's position is given the head of a **%(head)s**. The first of each
trio holds an **ear of corn**; the other two hold **knives**.
%(gloss_section)s
## What the texts say

**The name is the mechanism.** Nothing at these gates is fought. The dead person
recites the officers' names and makes a short speech — and the speeches are
credentials rather than pleas, statements of what the speaker has already done for
Osiris. Knowing what %(name)s is called is the whole of what is required to pass him.

**What this entry cannot tell you.** There is no cult, no epithet beyond the name, no
speech of his own, and no appearance outside this chapter. He is an office-holder in a
list, and the grade records exactly that. The comparative material — why the gates
are staffed this way, what the corn and the knives are for, and why the names are so
often repellent — is on the
[group page](../pages/the-gate-deities-of-the-underworld.md) rather than repeated here.

## Iconography

A god with the head of a **%(head)s**, seated at the entrance of the %(ordw)s Arit
[budge-1895].

## Cult and practice

None.

---

## Primary attestations

| Source | Locus | Attests |
|---|---|---|
| `[budge-1895]` | Book of the Dead ch. CXLVII, Papyrus of Ani | %(name)s as %(office)s of the %(ordw)s Arit |
| `[budge-1895]` | same chapter, vignette | the three guardians of the %(ordw)s Arit; this position %(head)s-headed |
%(gloss_row)s
## Sources

- `[budge-1895]` — Budge, *The Book of the Dead: The Papyrus of Ani* (1895), ch. CXLVII. Public domain, archived in `sources-texts/`. Budge caveat applies (`04-BIBLIOGRAPHY.md`): the transliterated name is reliable, any translated meaning is his interpretation.
- `[naville]` — Naville, *Todtenbuch*, cited by Budge for variant spellings. Public domain; not archived here.

## Open threads

- **Get Naville's variant spelling.** Budge footnotes alternatives for many of these names in hieroglyphs the OCR destroys; they are not captured in `data/arits.json`.
- Establish whether %(name)s appears in any recension other than Ani's, or in any composition other than chapter CXLVII. A second occurrence would raise this grade immediately.
- Confirm the head type against a published facsimile of plates XI–XII.
%(caret_thread)s
## Art notes

- Historical plate: plates XI–XII of the Papyrus of Ani, the seven Arits.
- New art: **hold the slot.** Twenty-one guardians differing only by head and office is a roster, not twenty-one characters. If the group is illustrated it should be one composition of the whole gate, never individual portraits.
""" % {
        "gen": GENERATED, "name": name, "office": office, "ordw": ordw,
        "grade": grade, "note": OFFICE_NOTE[office], "head": head,
        "others": others, "caret": caret, "gloss_line": gloss_line,
        "gloss_section": gloss_section, "gloss_row": gloss_row,
        "caret_thread": caret_thread,
    }


PYLON_WORD = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth",
              6: "sixth", 7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth"}


def render_pylon(name, num, gate, form, flags):
    ordw = PYLON_WORD[num]
    grade = "\u25d0 partial" if gate else "\u25cb name-only"

    gate_block = ""
    if gate:
        gate_block = (
            "\n> Lo, %s. **The name of the doorkeeper is %s.**\n"
            "\nThat is the whole of the speech at this gate, and note where the weight "
            "falls: the description is of **the gate**, not of the god standing in it. "
            "%s is named in the last clause, as an afterthought.\n" % (gate, name, name))
    else:
        gate_block = (
            "\nThe gate's own description is lost to footnote debris in the scan at this "
            "pylon \u2014 flagged `requires_verification` in `data/arits.json`. Every other "
            "pylon opens with one, addressed to the gate rather than to its keeper.\n")

    form_line = ("a **%s** figure, seated in a shrine" % form) if form else \
                "not recorded \u2014 the vignette description is lost in the scan"

    hippo = ""
    if form and "hippopotamus" in form:
        hippo = ("\n**The guardian here is a hippopotamus** with her fore-feet resting on "
                 "the buckle, the emblem of protection \u2014 which is the standing iconography "
                 "of [Taweret](taweret.md). Whether this gate is guarded by that goddess or "
                 "merely by a figure in her form is not stated, and this entry does not "
                 "assume. See open threads.\n")

    return """%(gen)s
# %(name)s — doorkeeper of the %(ordw)s pylon

**Status:** %(grade)s (2026-07-29) · **Badge:** New Kingdom · **Chips:** attested-in-roster · not-on-census
**Also known as:** as transliterated by Budge from the Papyrus of Ani
**Domains:** keeping the %(ordw)s of the ten pylons in the house of Osiris
**Cult centres:** none — a being of the Duat, known from one chapter
**Iconography:** %(form_line)s
**Related:** [the gates of Osiris](../pages/the-gate-deities-of-the-underworld.md)
**Group:** [the Gate Deities of the Underworld](../pages/the-gate-deities-of-the-underworld.md)

## Overview

%(name)s keeps the **%(ordw)s pylon** — one of ten gateways in the house of Osiris,
passed after the seven Arits.
%(hippo)s
## Attestation history

**Book of the Dead, chapter CXLVI**, in the Papyrus of Ani [budge-1895].
%(gate_block)s
## What the texts say

**The gate outranks its keeper.** Every pylon in this chapter is introduced by a
description of the gateway itself — and the gateway is **female**, addressed as a
lady with attributes, powers and, at the ninth, a measurement. The doorkeeper's name
arrives at the end of the sentence, unelaborated.

That is the reverse of the seven Arits, where the three officers are named first and
the hall is barely described. Something changes between chapters CXLVII and CXLVI:
the architecture stops being scenery and becomes the thing addressed.

**What this entry cannot tell you.** No cult, no epithet, no speech of his own, no
appearance outside this chapter. He is a name at the end of a formula. The
comparative material is on the
[group page](../pages/the-gate-deities-of-the-underworld.md).

## Cult and practice

None.

---

## Primary attestations

| Source | Locus | Attests |
|---|---|---|
| `[budge-1895]` | Book of the Dead ch. CXLVI, Papyrus of Ani | %(name)s as doorkeeper of the %(ordw)s pylon |
%(gate_row)s%(form_row)s
## Sources

- `[budge-1895]` — Budge, *The Book of the Dead: The Papyrus of Ani* (1895), ch. CXLVI. Public domain, archived in `sources-texts/`. Budge caveat applies (`04-BIBLIOGRAPHY.md`).
- `[naville]` — Naville, *Todtenbuch*, cited by Budge for variants. Public domain; not archived here.

## Open threads

- Establish whether %(name)s appears outside chapter CXLVI. A second occurrence would raise this grade.
- **Are the ten pylons and the seven Arits two stages of one journey, or two versions of one idea?** Budge prints them consecutively without comment; the vignettes put the Arits in the upper register and the pylons in the lower.
- **Identify the gates.** Each is described as a lady with attributes. Whether these are named goddesses elsewhere in the corpus is not established.
%(flag_thread)s
## Art notes

- Historical plate: plates XI–XII of the Papyrus of Ani, the lower register.
- New art: **hold the slot.** If this group is illustrated it should be the gate, not the keeper — the text's own emphasis.
""" % {
        "gen": GENERATED, "name": name, "ordw": ordw, "grade": grade,
        "form_line": form_line, "gate_block": gate_block, "hippo": hippo,
        "gate_row": ('| `[budge-1895]` | same chapter | the gate itself described: "%s" |\n' % gate) if gate else "",
        "form_row": ('| `[budge-1895]` | same chapter, vignette | the guardian as a %s figure |\n' % form) if form else "",
        "flag_thread": ("- **Recover what the scan lost here** (%s) \u2014 flagged in `data/arits.json`.\n"
                        % ", ".join(flags)) if flags else "",
    }


def main():
    if not DATA.exists():
        print("run scripts/extract-arits.py first")
        return 1
    data = json.loads(DATA.read_text())

    written = skipped = 0
    for a in data["arits"]:
        heads = a.get("heads") or []
        suspects = set(a.get("requires_verification", []))
        roster = [a.get(o) for o in ("doorkeeper", "watcher", "herald") if a.get(o)]
        for idx, office in enumerate(("doorkeeper", "watcher", "herald")):
            name = a.get(office)
            if not name:
                continue
            path = ENTRIES / ("%s.md" % slugify(name))
            if not writable(path):
                skipped += 1
                continue
            body = render(name, office, a["arit"],
                          heads[idx] if idx < len(heads) else "unrecorded",
                          GLOSSES.get(name), office in suspects, roster)
            if path.exists() and path.read_text() == body:
                continue
            path.write_text(body)
            written += 1

    for pl in data.get("pylons", []):
        name = pl.get("doorkeeper")
        if not name:
            continue
        path = ENTRIES / ("%s.md" % slugify(name))
        if not writable(path):
            skipped += 1
            continue
        body = render_pylon(name, pl["pylon"], pl.get("gate"),
                            pl.get("guardian_form"), pl.get("requires_verification", []))
        if path.exists() and path.read_text() == body:
            continue
        path.write_text(body)
        written += 1

    print("gate entries: %d written, %d skipped (hand-researched)" % (written, skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
