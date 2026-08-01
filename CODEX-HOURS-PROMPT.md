# Codex Prompt — the Twelve Hour Backgrounds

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
| 1 | `hour-01.jpg` | 2400×900 | NET-RA |
| 2 | `hour-02.jpg` | 2400×900 | UENES |
| 3 | `hour-03.jpg` | 2400×900 | NET-NEB-UA-KHEPER-AUT |
| 4 | `hour-04.jpg` | 2400×900 | ANKHET-KHEPERU |
| 5 | `hour-05.jpg` | 2400×900 | AMENT |
| 6 | `hour-06.jpg` | 2400×900 | METCHET-MU-NEBT-TUAT |
| 7 | `hour-07.jpg` | 2400×900 | THEPHET-ASAE |
| 8 | `hour-08.jpg` | 2400×900 | TEBAT-NETERU-S |
| 9 | `hour-09.jpg` | 2400×900 | BEST-ARIJ-ANKHET-KHEPERIT |
| 10 | `hour-10.jpg` | 2400×900 | METET-QA-UTCHEBU |
| 11 | `hour-11.jpg` | 2400×900 | name not recovered |
| 12 | `hour-12.jpg` | 2400×900 | THEN-NETEEU |

---

## THE TWELVE

### `hour-01.jpg` — Hour 1: NET-RA

**What is happening:** The sun has just died. Its boat enters the underworld and the crossing begins.

**Image:** The boat entering from the right, low on dark water. The western cliffs behind as a flat silhouette. The most visible image of the twelve — this is the reader's first impression of the descent.

**Veil at this hour:** light — this image will be clearly visible.

### `hour-02.jpg` — Hour 2: UENES

**What is happening:** Open water. The boat sails a river, and for now the going is easy.

**Image:** Open black water, the boat small and central. Reeds along the lower edge. Calm, wide, almost empty.

**Veil at this hour:** moderate.

### `hour-03.jpg` — Hour 3: NET-NEB-UA-KHEPER-AUT

**What is happening:** Still afloat, still sailing — the last of the easy country.

**Image:** The same river, but the banks closing in. Slightly tighter, slightly darker than Hour 2.

**Veil at this hour:** moderate.

### `hour-04.jpg` — Hour 4: ANKHET-KHEPERU

**What is happening:** The water runs out. The country changes completely and the boat can no longer sail.

**Image:** The water gone. Cracked ground, angular broken forms, the boat sitting on sand rather than floating. The composition should feel wrong compared to the three before it — that is the point of this hour.

**Veil at this hour:** moderate.

### `hour-05.jpg` — Hour 5: AMENT

**What is happening:** Seven gods and seven goddesses haul the boat by rope. From here it is dragged, not sailed.

**Image:** Fourteen figures — seven on each side — hauling the boat by a rope drawn taut across the frame. The rope is the strongest line in the image. Read as silhouettes, not portraits.

**Veil at this hour:** heavy — this image will be barely visible.

### `hour-06.jpg` — Hour 6: METCHET-MU-NEBT-TUAT

**What is happening:** The deepest point of the night, and the turn. The dead sun stands upright in his boat again.

**Image:** The deepest dark. The ram-headed figure standing upright in the shrine, a single small ochre light at the centre of an almost entirely black frame. Nearly buried by the veil, and it should be.

**Veil at this hour:** heavy — this image will be barely visible.

### `hour-07.jpg` — Hour 7: THEPHET-ASAE

**What is happening:** The serpent attacks. This is the hour at which the crossing can fail.

**Image:** An enormous serpent crossing the full width, and the boat small against it. Blades or spears meeting the coils. The most violent composition, still rendered flat and dark.

**Veil at this hour:** heavy — this image will be barely visible.

### `hour-08.jpg` — Hour 8: TEBAT-NETERU-S

**What is happening:** Past the worst of it. The gods of this region are addressed in their shrines.

**Image:** Rows of shrines receding into darkness, doors shut. Ordered, static, quiet after Hour 7. Architectural rather than figural.

**Veil at this hour:** heavy — this image will be barely visible.

### `hour-09.jpg` — Hour 9: BEST-ARIJ-ANKHET-KHEPERIT

**What is happening:** The middle of the return. The boat is under way again toward the east.

**Image:** The boat under way again, oars out, moving left to right for the first time — the return. Slightly lighter than Hours 6–8.

**Veil at this hour:** moderate.

### `hour-10.jpg` — Hour 10: METET-QA-UTCHEBU

**What is happening:** Serpent country. This division is dense with them — more than any other hour.

**Image:** Serpent country: many smaller serpents through the register rather than one large one. Dense, patterned, almost textile-like.

**Veil at this hour:** moderate.

### `hour-11.jpg` — Hour 11: name not recovered

**What is happening:** Nearly out. The last stretch before the horizon.

**Image:** The horizon appearing as a faint ochre line at the top edge. Mostly still dark, but with the first suggestion of an end.

**Veil at this hour:** moderate.

### `hour-12.jpg` — Hour 12: THEN-NETEEU

**What is happening:** Dawn. The sun leaves the underworld and is reborn as the scarab.

**Image:** Dawn. The scarab pushing the sun disk up at the right, the ochre at its strongest anywhere in the sequence, darkness falling away to the left. The release the whole page has been building toward.

**Veil at this hour:** light — this image will be clearly visible.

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
