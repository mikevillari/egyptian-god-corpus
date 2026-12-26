# Visual Assets — the design language and every slot

**2026-12-25** · All 213 expected files are present at the specified dimensions.
Of the 153 entries graded full or partial, 97 have a portrait and a card.
The other 56 have no current illustration brief. The site keeps those slots
empty even if older art remains on disk. Historical plates have their own
catalogue and captions.

### December additions

The seven pairs below are modern illustrations made with the built-in image
generator. The [prompt set](ARTWORK-2026-12-25.md) documents the drawing process.
The linked evidence guides the choice of subject and pose. Color,
line, framing and simplified details are editorial choices. The entry pages
include alt text and a short explanation from [the illustration notes](data/illustrations.json).

| Entry | Files | Evidence and limits |
|---|---|---|
| [Am-heh](entries/am-heh.md) | [Portrait](site/static/img/art-am-heh.jpg) · [Card](site/static/img/card-am-heh.jpg) | [Coffin Text 335, IV 311c–316a](https://www.sbl-site.org/wp-content/uploads/2024/11/9781628375602_OA.pdf#page=96) describes a dog’s face, human skin and a bend in a fiery lake. The folded ear is an artist’s choice. |
| [Hauron](entries/hauron.md) | [Portrait](site/static/img/art-hauron.jpg) · [Card](site/static/img/card-hauron.jpg) | The falcon shelters the child Ramesses II. The composition takes the upper part of Cairo JE 64735, illustrated in [Zivie-Coche, figure 3](https://escholarship.org/uc/item/7tr1814c). |
| [Imentet](entries/imentet.md) | [Portrait](site/static/img/art-imentet.jpg) · [Card](site/static/img/card-imentet.jpg) | Two ankhs and two human-headed birds from the inside of [Henettawy’s mummy board, Met 25.3.6](https://www.metmuseum.org/art/collection/search/551138). The emblem is simplified. |
| [Medjed](entries/medjed.md) | [Portrait](site/static/img/art-medjed.jpg) · [Card](site/static/img/card-medjed.jpg) | The covered figure and two birds follow [Greenfield Papyrus, sheet 12](https://www.mdpi.com/2076-0752/14/4/87#fig_body_display_arts-14-00087-f005). The identification with Medjed remains a proposal. |
| [Meret](entries/meret.md) | [Portrait](site/static/img/art-meret.jpg) · [Card](site/static/img/card-meret.jpg) | The figure extends both hands at the royal jubilee. The damaged headdress in [Met 09.180.18](https://www.metmuseum.org/art/collection/search/543994) is left out. |
| [Meretseger](entries/meretseger.md) | [Portrait](site/static/img/art-meretseger.jpg) · [Card](site/static/img/card-meretseger.jpg) | The woman-headed serpent, disk, plumes and three smaller snakes follow [Louvre E 16366](https://collections.louvre.fr/ark:/53355/cl010024549). The mountain is omitted. |
| [Sah](entries/sah.md) | [Portrait](site/static/img/art-sah.jpg) · [Card](site/static/img/card-sah.jpg) | A figure with a *was* sceptre and an *ankh* follows the description of diagonal star tables in the [Ancient Egyptian Astronomy glossary](https://aea.physics.mcmaster.ca/index.php/en/reference/glossary2). |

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

### Per-entry images

| Pattern | Ratio | Size | Track | Where |
|---|---|---|---|---|
| `art-<slug>.jpg` | 3:4 | 900×1200 | **new art** | Portrait slot beside the entry header |
| `card-<slug>.jpg` | 1:1 | 800×800 | **new art** | Square tile in the home page grid |
| `plate-<slug>.*` | varies | ~900px wide | **historical** | Sourced, not commissioned — see `data/plates.json` |

[The plate catalogue](data/plates.json) records 31 historical images and
their thumbnails, with sources and licenses. Reserve `plate-` filenames for
historical images. The site labels commissioned illustrations **New art**
and separately credits each **Historical plate**.

[The illustration brief](CODEX-ASSET-PROMPT.md) lists the file names and
the entries held back. Its source is the entry’s iconography and art notes.
Check the cited object or passage before drawing. Record qualifications in
the caption when the identification or appearance is uncertain.

### The Twelve Hours — 12 files

| Pattern | Ratio | Size | Where |
|---|---|---|---|
| `hour-01.jpg` … `hour-12.jpg` | 8:3 | 2400×900 | Background layer behind each hour band |

**These are backgrounds, not illustrations.** Each rides *underneath* the depth
veil on its band, so the deeper the hour the more the darkness buries it — Hour 1
and Hour 12 read clearly, Hours 6–7 are barely texture. That is deliberate: the
descent must always win over the art. Brief: `CODEX-HOURS-PROMPT.md`, generated
by `scripts/make-hours-prompt.py` from `data/hour-glances.json`.

**213 expected files** include 194 entry images, 12 hour backgrounds, the mark, the favicon, four home images and the bench frieze.

---

### The Bench as a map — 1 file, unbuilt

Salvaged from the retired `pages/the-assessors-of-maat.md`:

> The bench itself is **a diagram, not character art**: forty-two seats, each pinned to its
> town on a map of Egypt. **That map *is* the feature** — build it from the "comes forth from"
> column in `data/assessors-merged.json`.

Historical plate for the same page: **the judgment vignette**, Papyrus of Ani facsimile
`[budge-1895]`.

## 3. After an entry or illustration changes

```bash
python3 scripts/build-json.py
python3 scripts/make-asset-prompt.py
python3 scripts/check-assets.py
python3 site/build.py
```

The brief, the file audit and the site share the same [eligibility rule](scripts/art_eligibility.py).
A hold applies to the modern portrait, grid tile and sharing image. Historical
plates remain independent.

## 4. Where the design already does the work

Worth knowing so the art supports rather than fights it:

- **The grade pills** (● full, ◐ partial, ○ name-only, ⚠ audit, ☐ stub) are the
  site's signature UI and are pure CSS. They carry the honesty argument.
- **The descent** on the Twelve Hours page is generated: each hour's darkness is
  computed from its distance to the deepest hour. No images required.
- **The quarantine block** for Investigated claims is a diagonal-hatched, red-
  ruled panel that deliberately does not look like body prose.
- **The bench** is a 42-cell grid where seat 16 renders as a hatched "lost in the
  scan" tile. The gap is part of the design, not a bug to paper over.
