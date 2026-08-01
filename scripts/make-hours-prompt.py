#!/usr/bin/env python3
"""Generate CODEX-HOURS-PROMPT.md — the brief for the twelve hour backgrounds.

Per-hour subjects come from data/hour-glances.json and data/amduat-hours.json,
so the art brief cannot drift from what the corpus actually says about each
division. Re-run after editing either file.

    python3 scripts/make-hours-prompt.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "CODEX-HOURS-PROMPT.md"

HEAD = """# Codex Prompt — the Twelve Hour Backgrounds

Paste everything below the line into Codex. It is self-contained.

**Where the files go:** `site/static/img/` — the same flat folder as every other
asset, no subfolder. The build detects them by filename and needs no code
change. Verify a delivered batch with `python3 scripts/check-assets.py`, then
rebuild with `python3 site/build.py`.

---

## THE BRIEF

You are generating twelve **background bands** for the "Twelve Hours" page of a
scholarly reference site about ancient Egyptian religion. The page renders the
sun god's night journey through the underworld as a vertical descent: the reader
scrolls from dusk at Hour 1, into near-total darkness at Hours 6 and 7, and back
out to dawn at Hour 12.

### These are backgrounds, not illustrations — read this twice

Each image sits **behind** a dark veil whose opacity is computed from how deep
that hour is. At Hour 1 the veil is light and your image is clearly visible; by
Hour 6 the veil is heavy and your image is barely a texture; at Hour 12 it
lifts again.

That means:

- **Compose for low visibility.** Big, simple, readable shapes. A busy scene
  will turn to mud at Hour 6 and look like a smudge.
- **No small detail.** Nothing under roughly 40px will survive.
- **Leave the left half calm.** Body text — the hour number, the division name,
  and a line of italic English — sits over the left side at every hour.
- **Dark to begin with.** These are night scenes. If a full-strength image looks
  correct on a white page, it is far too bright here.
- **The descent must always win.** If your image is so striking it competes with
  the darkness curve, it is wrong for this page.

### House style

Egyptian tomb-wall register style, modernised. Hard contour lines, flat colour
fields, no photorealism, no 3D render, no airbrushed gradients, no glow effects.

**Palette — night range only:**

| Role | Hex |
|---|---|
| duat black (dominant) | `#0C0A0D` |
| deep violet (the night ground) | `#2A1B31` |
| bruised indigo | `#1D1426` |
| Egyptian blue (accent, sparing) | `#1B4C8C` |
| yellow ochre — the ONLY light source | `#C99036` |
| red ochre (accent, sparing) | `#A6402A` |

Yellow ochre is the sun. Use it as the single light in an otherwise dark frame,
and use very little of it. Nothing else in these images should glow.

**Absolutely never.** Papyrus texture. Gold gradients. Stars or galaxies.
Hieroglyph-shaped Latin lettering. Pyramids. Photographic skies. Any attempt at
real hieroglyphic inscriptions — decorative glyph-like marks as texture are
fine, actual text is not.

### Format

- **2400 × 900 px** (8:3), JPG, quality ~82.
- Filenames exactly as listed. Zero-padded: `hour-01.jpg` … `hour-12.jpg`.

---

## MANIFEST

| # | Filename | Size | Hour |
|---|---|---|---|
"""

TAIL = """
---

## THE THREAD RUNNING THROUGH ALL TWELVE

The same boat crosses all twelve images. Keep it recognisably the same vessel
throughout: a low Egyptian river craft, prow and stern curving up, with a shrine
amidships holding a **ram-headed** standing figure — this is Af, the dead sun.

What changes across the sequence is the **country around it** and **how the boat
moves**:

- Hours 1–3 it floats on water.
- Hour 4 the water fails and the land turns strange.
- Hours 5–6 it is dragged overland by rope.
- Hour 7 it is attacked.
- Hours 8–11 it is under way again, returning east.
- Hour 12 it emerges.

If a reader scrolls the whole page quickly, that progression — sail, drag,
fight, return, emerge — should be legible from the backgrounds alone even
though half of them are nearly buried in darkness.

## DELIVERY

Flat into `site/static/img/`. Twelve files. No subfolder, no variants, no
alternate crops.
"""


def main():
    glances = json.loads((ROOT / "data" / "hour-glances.json").read_text())
    amduat = json.loads((ROOT / "data" / "amduat-hours.json").read_text())
    names = {d["hour"]: d.get("division_name") for d in amduat["divisions"]}
    by_hour = {g["hour"]: g for g in glances["hours"]}

    # Per-hour art direction. Subject follows the glance line, which is itself
    # grounded in the archived source text; the visual note is composition only.
    art = {
        1: "The boat entering from the right, low on dark water. The western cliffs "
           "behind as a flat silhouette. The most visible image of the twelve — this is "
           "the reader's first impression of the descent.",
        2: "Open black water, the boat small and central. Reeds along the lower edge. "
           "Calm, wide, almost empty.",
        3: "The same river, but the banks closing in. Slightly tighter, slightly darker "
           "than Hour 2.",
        4: "The water gone. Cracked ground, angular broken forms, the boat sitting on "
           "sand rather than floating. The composition should feel wrong compared to the "
           "three before it — that is the point of this hour.",
        5: "Fourteen figures — seven on each side — hauling the boat by a rope drawn "
           "taut across the frame. The rope is the strongest line in the image. Read as "
           "silhouettes, not portraits.",
        6: "The deepest dark. The ram-headed figure standing upright in the shrine, a "
           "single small ochre light at the centre of an almost entirely black frame. "
           "Nearly buried by the veil, and it should be.",
        7: "An enormous serpent crossing the full width, and the boat small against it. "
           "Blades or spears meeting the coils. The most violent composition, still "
           "rendered flat and dark.",
        8: "Rows of shrines receding into darkness, doors shut. Ordered, static, quiet "
           "after Hour 7. Architectural rather than figural.",
        9: "The boat under way again, oars out, moving left to right for the first time "
           "— the return. Slightly lighter than Hours 6–8.",
        10: "Serpent country: many smaller serpents through the register rather than one "
            "large one. Dense, patterned, almost textile-like.",
        11: "The horizon appearing as a faint ochre line at the top edge. Mostly still "
            "dark, but with the first suggestion of an end.",
        12: "Dawn. The scarab pushing the sun disk up at the right, the ochre at its "
            "strongest anywhere in the sequence, darkness falling away to the left. The "
            "release the whole page has been building toward.",
    }

    rows = "".join(
        f"| {h} | `hour-{h:02d}.jpg` | 2400×900 | {names.get(h) or 'name not recovered'} |\n"
        for h in range(1, 13)
    )

    blocks = ""
    for h in range(1, 13):
        g = by_hour.get(h, {})
        veil = ("light — this image will be clearly visible" if h in (1, 12) else
                "heavy — this image will be barely visible" if h in (5, 6, 7, 8) else
                "moderate")
        blocks += f"""
### `hour-{h:02d}.jpg` — Hour {h}: {names.get(h) or 'name not recovered'}

**What is happening:** {g.get('glance', '')}

**Image:** {art[h]}

**Veil at this hour:** {veil}.
"""

    OUT.write_text(HEAD + rows + "\n---\n\n## THE TWELVE\n" + blocks + TAIL)
    print(f"wrote {OUT.name}: 12 hour backgrounds specified")


if __name__ == "__main__":
    main()
