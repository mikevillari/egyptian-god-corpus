# Visual Assets — the design language and every slot

**Status:** complete — all 48 assets delivered and live (2026-07-29)

**All 48 slots are filled and no placeholders remain.** The system below stays
in place for any future art: drop a correctly named file into
`site/static/img/`, run `python3 scripts/check-assets.py` to confirm the name
and dimensions, then `python3 site/build.py`. Nothing else needs editing.

---

## 1. The design language

### The palette is the actual pigment set

Not "Egypt colours" — the specific pigments Egyptian painters ground and used.
This is the single decision that separates the site from every gold-gradient
pyramid site on the internet.

| Token | Hex | Pigment |
|---|---|---|
| limestone | `#EFE7D7` | gypsum plaster ground |
| plaster | `#F7F2E7` | the lighter wash |
| ochre red | `#A6402A` | red ochre |
| ochre yellow | `#C99036` | yellow ochre |
| Egyptian blue | `#1B4C8C` | *ḥsbḏ-jrjt*, the first synthetic pigment |
| malachite | `#2F6B52` | green frit |
| carbon | `#17130F` | lamp black |
| duat | `#0C0A0D` | the underworld; used only in the descent |

### The site is lit

Daylight on limestone. Warm, high-key, generous whitespace. **The one exception
is the Twelve Hours page**, which descends into the Duat and goes properly dark
— hours 1 and 12 are near-dawn, hours 6 and 7 are almost black. That contrast is
earned by the subject matter, and it is the site's best moment.

### Never

Papyrus texture. Gold gradients. Hieroglyph-shaped Latin lettering. Sand dunes.
Photorealistic renders. Anything that looks like an adventure film poster.

### The two-track rule

**Historical plates** (public-domain engravings) and **new art** are never
presented as the same thing, and new art is never passed off as ancient. Both
tracks are always labelled. New art must use **only attested iconography** —
the crown, animal, colour, and objects the sources actually specify. Do not
invent attributes to make an image more striking.

---

## 2. Every slot

Files go in `site/static/img/`. Formats: `.jpg` for imagery, `.svg` for the mark.

### Global — 1 file

| File | Size | Where |
|---|---|---|
| `mark-feather.svg` | 64×64 (renders at 22px) | The masthead wordmark, every page |

The mark is **the feather of Maat** — the standard everything is weighed
against. Monoline, single colour (inherits ochre red `#A6402A`), no fill, must
read at 22 pixels. It is the whole thesis of the site in one glyph: a measure.

### Home page — 4 files

| File | Ratio | Size | Where |
|---|---|---|---|
| `hero-horizon.jpg` | 21:9 | 2400×1030 | Full-bleed hero behind the title |
| `gate-hours.jpg` | 4:3 | 1200×900 | "The Twelve Hours" gateway card |
| `gate-bench.jpg` | 4:3 | 1200×900 | "The Bench of Forty-Two" gateway card |
| `gate-audit.jpg` | 4:3 | 1200×900 | "The Audit" gateway card |

The hero sits under a **light scrim** (`rgba(239,231,215,.34→.95)` top to
bottom), so it must survive being washed out at the bottom third where the
title, tagline, and search box sit. Keep detail and interest in the **upper
half**; keep the lower-left quiet.

### The Bench — 1 file

| File | Ratio | Size | Where |
|---|---|---|---|
| `bench-hall.jpg` | 21:6 | 2400×686 | Wide frieze above the 42-seat grid |

A frieze, read left to right, in the register format of a tomb wall. This is
literally a row of seated judges — the composition is doing what the ancient
composition did.

### Per-entry — 2 files each, 15 entries currently

| Pattern | Ratio | Size | Track | Where |
|---|---|---|---|---|
| `art-<slug>.jpg` | 3:4 | 900×1200 | **new art** | Portrait slot beside the entry header |
| `card-<slug>.jpg` | 1:1 | 800×800 | **new art** | Square tile in the home page grid |
| `plate-<slug>.*` | varies | ~900px wide | **historical** | Sourced, not commissioned — see `data/plates.json` |

**14 historical plates are now sourced** by `scripts/fetch-plates.py` from
Wikimedia Commons, public domain only, each with its licence and source link.
Never generate art into a `plate-` filename.

**The two tracks are separate files with separate captions rendered on the page.**
`art-*` publishes under "New art — drawn for this reference from the attested
iconography. Not an ancient image." `plate-*` publishes under "Historical plate
— public domain." Generated images must never be given a `plate-` filename.

Slugs needing art now (grade ● full and ◐ partial):

`ammit` · `amun` · `anubis` · `apophis` · `hathor` · `horus` · `isis` · `maat` ·
`nephthys` · `osiris` · `ptah` · `ra` · `sekhmet` · `set` · `thoth`

Per-god iconography is specified in `CODEX-ASSET-PROMPT.md`, generated directly
from each entry's attested `iconography` field. **Use it exactly.** The whole
point of this corpus is that its claims are traceable; the art has to hold the
same line.

### The Twelve Hours — 12 files

| Pattern | Ratio | Size | Where |
|---|---|---|---|
| `hour-01.jpg` … `hour-12.jpg` | 8:3 | 2400×900 | Background layer behind each hour band |

**These are backgrounds, not illustrations.** Each rides *underneath* the depth
veil on its band, so the deeper the hour the more the darkness buries it — Hour 1
and Hour 12 read clearly, Hours 6–7 are barely texture. That is deliberate: the
descent must always win over the art. Brief: `CODEX-HOURS-PROMPT.md`, generated
by `scripts/make-hours-prompt.py` from `data/hour-glances.json`.

**Total: 48 files** (1 mark + 4 home + 1 frieze + 30 per-entry + 12 hours).

---

### The Bench as a map — 1 file, unbuilt

Salvaged from the retired `pages/the-assessors-of-maat.md`:

> The bench itself is **a diagram, not character art**: forty-two seats, each pinned to its
> town on a map of Egypt. **That map *is* the feature** — build it from the "comes forth from"
> column in `data/assessors-merged.json`.

Historical plate for the same page: **the judgment vignette**, Papyrus of Ani facsimile
`[budge-1895]`.

## 3. Priority order

If assets arrive in batches, this is the order that improves the site fastest:

1. **`mark-feather.svg`** — appears on all 543 pages.
2. **`hero-horizon.jpg`** — the front door.
3. **The three `gate-*.jpg`** — the home page is mostly empty without them.
4. **`card-*.jpg` for the 15** — fills the featured grid.
5. **`bench-hall.jpg`** — the Bench page's one image.
6. **`art-*.jpg` for the 15** — nice, not load-bearing.

---

## 4. After assets land

```bash
python3 site/build.py     # placeholders swap for real files automatically
python3 site/serve.py     # preview at http://127.0.0.1:8765/
```

`build.py` prints which slots are still empty at the end of every run, so the
remaining work is always visible.

---

## 5. Where the design already does the work

Worth knowing so the art supports rather than fights it:

- **The grade pills** (● full, ◐ partial, ○ name-only, ⚠ audit, ☐ stub) are the
  site's signature UI and are pure CSS. They carry the honesty argument.
- **The descent** on the Twelve Hours page is generated: each hour's darkness is
  computed from its distance to the deepest hour. No images required.
- **The quarantine block** for Investigated claims is a diagonal-hatched, red-
  ruled panel that deliberately does not look like body prose.
- **The bench** is a 42-cell grid where seat 16 renders as a hatched "lost in the
  scan" tile. The gap is part of the design, not a bug to paper over.
