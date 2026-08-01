#!/usr/bin/env python3
"""Generate CODEX-ASSET-PROMPT.md — the image-generation brief.

Per-god specifications are pulled straight from each entry's attested
`iconography` field, so the art brief cannot drift from the research. Re-run it
whenever new entries reach ● full or ◐ partial and the prompt updates itself.

    python3 scripts/make-asset-prompt.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "CODEX-ASSET-PROMPT.md"

HEADER = """# Codex Asset Prompt — the Egyptian God Corpus

Paste everything below the line into Codex. It is self-contained.

Assets go into `site/static/img/` using the **exact filenames** given. The site
already has every slot wired with a labelled placeholder, so a correctly named
file drops straight in with no code changes.

---

## THE BRIEF

You are generating images for a scholarly reference site about ancient Egyptian
religion. The site's entire proposition is that its claims are traceable to
dated sources. **The art has to hold the same line: no invented attributes.**

### House style — read this before generating anything

**Medium.** Egyptian wall-painting register style, modernised. Hard, confident
contour lines. Flat colour fields. Minimal gradient. No soft airbrushed
shading, no photorealism, no 3D render look, no digital-painting gloss.
Think a well-printed archaeological plate redrawn by a designer who understands
the originals — not a fantasy illustration.

**Palette — use these values, they are the actual pigments Egyptian painters
ground.** Do not add colours outside this set.

| Role | Hex |
|---|---|
| limestone ground | `#EFE7D7` |
| lighter plaster | `#F7F2E7` |
| red ochre | `#A6402A` |
| yellow ochre | `#C99036` |
| Egyptian blue | `#1B4C8C` |
| malachite green | `#2F6B52` |
| carbon black | `#17130F` |
| duat black (descent imagery only) | `#0C0A0D` |

**Composition.** Frontal or strict profile, as the originals are. Figures sit on
a groundline. Generous negative space — the site's layout is airy and the images
must not fight it. Compose for the stated aspect ratio; do not letterbox.

**Absolutely never.** Papyrus texture overlays. Gold or bronze gradients.
Hieroglyph-shaped Latin lettering. Sand dunes and camels. Pyramids used as
generic set dressing. Glowing eyes. Anything resembling an adventure-film
poster. Any attribute not listed in the per-image spec below.

**On hieroglyphs.** Decorative hieroglyph-like marks are fine as texture. Do not
attempt real inscriptions — a wrong inscription on a reference site about
verifiability is worse than none.

---

## MANIFEST — every file, one checklist

Deliver exactly these names. The site matches on the filename, so a typo fails
silently as an empty placeholder.

{MANIFEST}

---

## THE FILES
"""

FOOTER = """
---

## DELIVERY — FILENAMES ARE THE INTERFACE

The site loads images **by exact filename**. There is no lookup table and no fuzzy
matching: a name that is off by one character loads nothing and renders an empty
placeholder, silently, with no error anywhere.

**Copy the name from the manifest. Do not derive it, tidy it, or improve it.**

These five are the ones that actually happen — all five break the site:

| Wrong | Right | Why it happens |
|---|---|---|
| `art-Heptet.jpg` | `art-heptet.jpg` | **Slugs are lowercase.** Never title-case a god's name. |
| `art-heptet.jpeg` | `art-heptet.jpg` | **The extension is `.jpg`**, three letters, always. |
| `card_reret.jpg` | `card-reret.jpg` | **Separator is a hyphen**, never an underscore. |
| `art-qetesh (1).jpg` | `art-qetesh.jpg` | No duplicate markers, no ` (1)`, no `-1`, no `-final`, no `-v2`. |
| `art-nebt-ankh.jpg` | `art-neb-t-ankh.jpg` | **Slugs are not spellings.** Several contain hyphens in places that look wrong — `neb-t-ankh`, `neb-au-t-ab`, `hra-f-ha-f`, `khesef-hra-asht-kheru`. Reproduce them character for character. |

- `.jpg` at quality ~85 for imagery; `.svg` for the mark.
- Exact pixel dimensions as given — the layout does not rescale.
- Flat files, no subfolders, all into `site/static/img/`.
- **One file per slot.** Do not deliver variants for choosing between; pick one.

After the files land, `python3 scripts/check-assets.py` reports every slot as
present / missing / wrong-size, and **pairs any misnamed file with the slot it was
meant for and prints the `mv` command to fix it.**

## PRIORITY

If generating in batches, this order improves the site fastest:

1. `mark-feather.svg` — it appears on all 543 pages
2. `hero-horizon.jpg` — the front door
3. the three `gate-*.jpg` — the home page is bare without them
4. the `card-*.jpg` set — fills the featured grid
5. `bench-hall.jpg`
6. the `art-*.jpg` set

## WHY THESE ARE NAMED `art-` AND NOT `plate-`

The site keeps two separate image tracks and labels both on the page. Anything
you generate is **new art**, published under a caption that says so — "Drawn for
this reference from the attested iconography. Not an ancient image." The
`plate-*` filenames are reserved for genuine public-domain historical
engravings, which carry their own caption with work and date.

Do not generate anything named `plate-*`. Passing new art off as an ancient
image is the one failure this project cannot absorb.

## THE ONE RULE

Every per-god spec below is transcribed from that entry's **attested
iconography** in the research corpus. Where a spec says "green or black skin" or
"forked upright tail", that is what the sources say and it is not a stylistic
suggestion. **If a detail is not in the spec, do not add it.** If something in a
spec seems visually awkward — the Set animal in particular is meant to be an
unplaceable creature, not a recognisable real animal — that awkwardness is the
attested reading and should be preserved, not resolved.
"""

GLOBAL_FILES = """
### 1. `mark-feather.svg` — 64×64 SVG

The site's mark, shown at 22 pixels in the header of every page.

**Subject:** a single ostrich feather — the feather of Maat, the standard the
heart is weighed against.

**Requirements:** monoline, single path if possible, **no fill**, stroke only,
`currentColor` so CSS can tint it. Must stay legible at 22px — reduce to the
essential silhouette: the shaft and the asymmetric vane. Vertical. No frame, no
background, no cartouche.

This glyph is the site's whole thesis: a measure.

---

### 2. `hero-horizon.jpg` — 2400×1030 (21:9)

Full-bleed hero behind the site title on the home page.

**Subject:** first light over the Nile valley — the limestone cliffs of the west
bank, the river band, the cultivated strip. Wide, calm, atmospheric. Dawn, not
noon.

**Critical constraint:** the image sits under a light scrim that fades from 34%
to 95% opacity top-to-bottom, and the title, tagline, and search box overlay the
**lower left**. So: keep the visual interest in the **upper half**; keep the
lower-left third quiet and low-contrast. It must survive being washed out.

Treat it as a painted register, not a photograph.

---

### 3. `gate-hours.jpg` — 1200×900 (4:3)

Gateway card for the Twelve Hours page — the only dark card on the home page.

**Subject:** the solar barque entering the underworld. The boat in profile, the
ram-headed night form of Ra standing in its shrine, the water beneath. Darkness
closing at the edges.

**Palette exception:** this one is allowed to go to duat black `#0C0A0D` as the
dominant field, with yellow ochre as the only light source.

---

### 4. `gate-bench.jpg` — 1200×900 (4:3)

Gateway card for the Bench of Forty-Two.

**Subject:** a row of seated judges in strict profile, on a groundline,
receding to the right. Each identical in posture — the repetition *is* the
subject. Limestone ground, red ochre and Egyptian blue on the figures.

No individual characterisation. They are a bench, not portraits.

---

### 5. `gate-audit.jpg` — 1200×900 (4:3)

Gateway card for the provenance audit.

**Subject:** a scribe's palette and reed pens beside a partially erased
cartouche — the chiselled-out name. The image is about **verification and the
gaps in the record**, not about a god.

Restrained, almost still-life. Carbon black and limestone dominant.

---

### 6. `bench-hall.jpg` — 2400×686 (21:6)

Wide frieze above the 42-seat grid on the Bench page.

**Subject:** the hall of the Two Truths as a continuous register read left to
right — the balance at the centre-left, the row of seated assessors extending
right. Flat, banded, architectural.

This is the one image on the site that should read most like an actual tomb
wall.
"""


def spec_block(i, e):
    name = e["display_name"]
    slug = e["slug"]
    icon = re.sub(r"\*", "", e.get("iconography", "")).strip()
    epi = e.get("epithet", "")
    return f"""
### {i}. `card-{slug}.jpg` — 800×800 (1:1) and `art-{slug}.jpg` — 900×1200 (3:4)

**{name}** — {epi}

**Attested iconography, transcribed from the corpus — use only this:**
> {icon}

**`card-{slug}.jpg` (square):** bust or upper-body, frontal or profile per the
iconography above, centred, on a flat limestone ground. It sits in a grid of
tiles, so keep the composition simple and the silhouette strong.

**`art-{slug}.jpg` (portrait 3:4):** full figure, standing or seated on a
groundline, in the manner of a tomb-wall register. More room for the attributes
listed above — include the held objects and emblems named, and nothing else.
"""


def manifest(art):
    rows = [
        ("mark-feather.svg", "64×64", "SVG", "the feather of Maat — site mark"),
        ("hero-horizon.jpg", "2400×1030", "JPG", "home hero, dawn over the Nile"),
        ("gate-hours.jpg", "1200×900", "JPG", "gateway — the solar barque descending"),
        ("gate-bench.jpg", "1200×900", "JPG", "gateway — the row of judges"),
        ("gate-audit.jpg", "1200×900", "JPG", "gateway — scribe's palette, erased cartouche"),
        ("bench-hall.jpg", "2400×686", "JPG", "wide frieze, hall of the Two Truths"),
    ]
    for e in art:
        s, n = e["slug"], e["display_name"]
        rows.append((f"card-{s}.jpg", "800×800", "JPG", f"{n} — square tile"))
        rows.append((f"art-{s}.jpg", "900×1200", "JPG", f"{n} — portrait, new art"))
    out = ["| # | Filename | Dimensions | Format | Subject |", "|---|---|---|---|---|"]
    for i, (f, d, fmt, subj) in enumerate(rows, 1):
        out.append(f"| {i} | `{f}` | {d} | {fmt} | {subj} |")
    out.append("")
    out.append(f"**{len(rows)} files total.** All flat into `site/static/img/` — no subfolders.")
    return "\n".join(out)


# An entry's "New art:" note is the corpus deciding whether the figure may be drawn at
# all, and for a great many it says no: `baal` is "hold the slot, and hold it loudly —
# this is the corpus's clearest case of a god with a cult and no recorded image";
# `mandulis` is "not yet, no iconography is attested here at all"; `naunet`, `kneph`,
# `anit`, `renenutet`, `satet`, `seshat` and the whole gate-keeper roster all refuse for
# their own stated reasons.
#
# Grade does not encode that. A god can be ◐ partial on a firm cult and a dated temple
# and still have no attested appearance, so selecting on grade alone hands Codex 136
# gods and asks it to invent faces for the ones the research deliberately left blank.
# That is the single failure this project cannot absorb, and the brief's own footer says
# so. So the refusals are honoured here, and listed in the output rather than dropped
# silently — a held slot is a finding, not an omission.
REFUSES = re.compile(r"^\**\s*(hold|none|not recommended|not yet|no\b)", re.I)


def art_verdict(slug):
    """(may_draw, note) from the entry's own Art notes section."""
    f = ROOT / "entries" / f"{slug}.md"
    if not f.exists():
        return True, ""
    m = re.search(r"##\s*Art notes(.*)$", f.read_text(), re.S)
    if not m:
        return True, ""
    na = re.search(r"New art:\s*(.+?)(?:\n- |\n##|\Z)", m.group(1), re.S)
    if not na:
        return True, ""
    note = re.sub(r"\s+", " ", na.group(1)).strip()
    return (not REFUSES.match(note)), note


def held_table(held):
    out = ["| God | Why the slot is held |", "|---|---|"]
    for name, note in held:
        out.append(f"| **{name}** | {note[:170].rstrip()} |")
    return "\n".join(out)


def main():
    data = json.loads((ROOT / "data" / "entries.json").read_text())
    cand = [e for e in data["entries"] if e.get("grade") in ("full", "partial")]

    art, held = [], []
    for e in sorted(cand, key=lambda x: x["display_name"]):
        ok, note = art_verdict(e["slug"])
        # An entry with no iconography recorded has nothing to transcribe either.
        icon = re.sub(r"\*", "", e.get("iconography", "")).strip()
        if not ok or not icon or re.match(r"not (described|stated|recorded)", icon, re.I):
            held.append((e["display_name"], note or f"no attested iconography — \"{icon[:90]}\""))
        else:
            art.append(e)

    parts = [HEADER.replace("{MANIFEST}", manifest(art)), GLOBAL_FILES,
             "\n---\n\n## PER-GOD IMAGES\n\n"
             f"{len(art)} entries, two files each — {len(art) * 2} images.\n"]
    for i, e in enumerate(art, start=7):
        parts.append(spec_block(i, e))

    parts.append(f"""
---

## DO NOT GENERATE THESE — {len(held)} HELD SLOTS

These gods are ● full or ◐ partial in the corpus and are **deliberately absent from
the brief above**. Each has a cult, or a text, or a dated temple — and **no attested
appearance**. The research says so in each entry's own art note, reproduced here.

**Do not draw them, do not infer them from a similar god, and do not fill the gap
from general knowledge about Egyptian religion.** A god with a documented cult and no
surviving image is a real historical result, and the blank is the finding. This table
is the reason the brief is {len(art)} gods and not {len(art) + len(held)}.

{held_table(held)}
""")
    parts.append(FOOTER)

    OUT.write_text("".join(parts))
    total = 6 + len(art) * 2
    print(f"wrote {OUT.name}: {total} assets specified "
          f"({len(art)} gods × 2, plus 6 global) | {len(held)} slots held")


if __name__ == "__main__":
    main()
