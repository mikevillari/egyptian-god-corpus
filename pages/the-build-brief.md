# The Build Brief — architecture and art direction

**Status:** first draft 2026-07-28 · **Type:** internal production handoff, not
display prose. The counterpart of `../Night Parade Research/pages/the-codex-brief.md`.

---

## 1. The provenance badge system (the site's signature UI)

The Night Parade site's best idea, re-cut for Egypt. Where yokai badges grade a
creature by *how real its folklore is*, Egyptian badges grade a god by **how
deep in the record it goes** — which is the equivalent question, and a sharper
one, because the strata are dated.

| Badge | Meaning | Example |
|---|---|---|
| **Early Dynastic** | on Predynastic or Early Dynastic objects — palettes, labels, seal impressions, royal names — before any religious text | Neith, Set, Bata, Apis |
| **Old Kingdom** | in the Pyramid Texts — the deepest textual stratum, c. 2350 BCE | Atum, Ra, Osiris, Nut |
| **Middle Kingdom** | first appears in the Coffin Texts | many Duat demons |
| **New Kingdom** | first appears in the Book of the Dead or the underworld books | the gate guardians, the hour-deities |
| **Late & Ptolemaic** | first attested in the great temple theologies | local Edfu and Dendera gods |
| **Greco-Roman** | known mainly through outside or syncretic sources | Serapis, Hermes Trismegistus |
| **Modern reception** | 19th-century onward, with a birth certificate | Golden Dawn and Thelemic constructions |

**Overlay chips**, applied where the entry says so:

- **attested-name-only** — a name and a function, nothing more survives. Worn
  openly; see `00-README` rule 5.
- **epithet** — resolved to a byname of another god rather than an independent
  deity.
- **suspected contamination** — one of the flagged 17; the audit verdict is the
  entry.
- **living practice** — an active site, festival, or contemporary worship.
- **Nubian / Kushite** — cultural framing required; entered through its framing
  page.
- **documentary register** — excavation, remains, repatriation. No delight voice.

The badge is not decoration. It is the answer to the question every pantheon
page on the internet dodges: *says who, and when?*

## 2. Site architecture

1. **Homepage → the utility hub.** Search across every display name, headword,
   and variant (per `05-TRANSLITERATION.md` rule 5 — "Auset" must land on Isis).
   Entrances to the nomes, the hours, and the spine.
2. **Entry subpages,** generated from `entries/*.md` by a small Python generator
   in Source — no frameworks, house convention. Page anatomy:
   - Display name + headword + epithet; the *Also known as* line;
   - Provenance badge + overlay chips + nome/cult-centre tag;
   - Display prose, order preserved;
   - Art: historical plate and/or new art, always labelled (§4);
   - **The record** — Sources as footnotes keyed to the bracketed citations;
   - **Open questions** — rendered, lightly styled, small. Showing the seams is
     a feature;
   - Related links.
3. **The Nome Atlas — the primary navigation.** Forty-two nomes, each with its
   tutelary deity and cult centre, most of them places that still stand and can
   be visited. This is the structural advantage over the yokai build, where the
   atlas was a bonus: here nearly every god has an address.
4. **The Twelve Hours — the spine.** The Amduat's night journey is the reading
   order and the interface metaphor: the site descends hour by hour through the
   underworld, darkening, and dawns at the twelfth. It is the direct
   counterpart of the Night Parade's ōmagatoki framing, and it is *warranted by
   the primary text down to the furniture* — each hour has its own named
   guardians, its own gate, its own hazard. The Book of Gates supplies the
   doors.
5. **Feature modes:**
   - **The Weighing of the Heart** — BD 125 as an interactive set-piece: forty-two
     assessors, each with a home town and one specific sin. Pins to the atlas.
   - **The Rival Creations** — Heliopolis, Hermopolis, and Memphis presented
     side by side as three simultaneous orthodoxies, not a progression.
   - **Org-chart interludes** — the Ennead as a family tree; the Ogdoad as four
     pairs; the Four Sons of Horus mapped to the canopic jars and their guardian
     goddesses.
6. **Provenance footnotes site-wide:** citation keys resolve against
   `04-BIBLIOGRAPHY.md` plus each entry's Sources block. The excluded
   aggregators stay excluded everywhere.

## 3. Aesthetic direction

Explicitly *not* Night Parade's twilight-and-ink. Decided 2026-07-28: own
domain, own look.

- **Palette:** limestone, sun-bleached ochre, lapis, malachite, carbon black.
  The actual pigment set of Egyptian wall painting — Egyptian blue, green
  frit, red and yellow ochre, carbon black, gypsum white. Sourcing the palette
  from the material record rather than from "gold and sand" is the whole
  difference between this and every other Egypt site.
- **Light:** the site is *lit*, where Night Parade is dark. The exception is the
  hours spine, which descends into the Duat and goes black — earned contrast.
- **Type:** high-contrast serif for display, with a transliteration face that
  actually renders ꜣ ꜥ ḥ ḫ ẖ š ṯ ḏ correctly. Test this early; it is a real
  constraint, not a nicety.
- **Never:** hieroglyph-shaped Latin lettering, papyrus texture, gold gradients,
  Indiana Jones anything.

## 4. Art direction — the two-track rule

Inherited unchanged from the Night Parade build:

- **Track 1 — historical plates.** Public-domain engravings and facsimiles
  (`02-PRIMARY-CORPORA.md`), always labelled with work, date, and plate number.
  Egypt is unusually rich here; the plate pass should be easier than the yokai
  one, and plates should carry more of the load.
- **Track 2 — new art.** Generated profiles from each entry's *attested* form —
  the iconography the texts and walls actually specify, never invented
  attributes. Logged in an art manifest (file, prompt, kind, licence, date).
- The two tracks are never presented as the same thing, and new art is never
  passed off as ancient.

Register discipline: documentary-register entries get maps and diagrams, never
character art. The same rule that keeps grief material sober in the yokai build.

## 5. Open decisions

- Domain name.
- Whether the structured-data layer gets its own public repo (the Night Parade
  Bestiary pattern) or ships as JSON from the site.
- Transliteration font licensing.
