# Site Build Spec — what to build and what it consumes

**Status:** ready to build (2026-07-28) · **Type:** implementation handoff

This is the document to build the site from. It assumes the Night Parade
pipeline shape — a Python generator in `Source/`, output to `dist/`, no
frameworks, hand-written CSS — and specifies what this project needs on top of
that.

Everything below consumes files that **already exist**. Nothing here is blocked
on further research.

---

## 1. The data contract

The generator reads **only** from `data/`. It never parses `entries/*.md`
directly — `scripts/build-json.py` has already done that.

| File | Contains | Use |
|---|---|---|
| `data/entries.json` | all 536 entries, with grades and counts | the whole site |
| `data/entries/<slug>.json` | one entry | entry pages |
| `data/master-index.json` | the 497-name census + 19 groups | search, roster page |
| `data/assessors-merged.json` | the 42-seat bench | the BD 125 set-piece |
| `data/amduat-hours.json` | 12 divisions of the night | the hours spine |
| `data/book-of-gates.json` | 11 gate names | the hours spine |
| `data/seven-hathors.json` | two variant lists of seven | the Hathor entry, local-forms feature |
| `data/roster-crossmatch.md` | census names resolved to rosters | the methodology page |
| `data/provenance-audit.md` | the contamination register | the audit index |
| `data/audit-verdicts.json` | 17 resolved verdicts | the audit index |
| `data/budge-index-candidates.json` | ~3,770 unverified name candidates | **do not publish as entries** — see §6 |

**Entry JSON fields** (absent fields are omitted, never null):

```
slug, display_name, headword, epithet, grade, status_date, generated,
badge, chips[], also_known_as[], domains[], cult_centres[], iconography,
family[], related[], sections{}, investigated_claims{verified,body},
attestations[{source,locus,attests}], sources[], open_threads[], art_notes[]
```

**The one rule the front end must never break:** `attestations` is citable;
`investigated_claims` is not. They must be rendered differently and must never
be merged. See §4.

---

## 1b. Launch switches — read this before deploying

Both live at the top of `site/build.py`:

| Flag | Default | What it does |
|---|---|---|
| `NOINDEX` | `True` | Emits `<meta robots="noindex">` on every page **and** a blocking `robots.txt`. **Set to `False` on launch day** — nothing else gates discoverability. |
| `BASE_URL` | `""` | Absolute origin for canonical links, OpenGraph images, and `sitemap.xml`. Set once the domain is decided. |

`build.py` prints a reminder about both at the end of every run, so this cannot
be forgotten silently.

## 1c. SEO

- **Every page has a distinct meta description** — 557 unique across 557 pages,
  zero duplicates. Built by `search_description()`: an entry's opening
  retelling sentence where one exists, otherwise a grade-appropriate line. The
  earlier version used the epithet, which meant 460 stub pages all shared the
  description "unresearched".
- **JSON-LD** — `WebSite` on the home page, `Article` on entries.
- **OpenGraph + Twitter card** on every page; `og:image` and `rel=canonical`
  activate as soon as `BASE_URL` is set.
- `sitemap.xml`, `robots.txt`, `favicon.svg`, and a `404.html` that offers
  search rather than an apology.
- **`NOINDEX = True` blocks all of it deliberately.** Flip it on launch day.

## 2. Routes

```
/                         home — search, the spine, the wings
/god/<slug>/              entry page (536 of them)
/hours/                   the twelve hours (the spine)
/hours/<n>/               one hour: division, gate, its beings
/assessors/               the 42-seat bench, the set-piece
/atlas/                   the nome atlas (needs the nome roster — see §6)
/method/                  how this reference works: grades, tiers, the Budge problem
/audit/                   the contamination register + the 17 verdicts
/sources/                 generated from 04-BIBLIOGRAPHY.md + every entry's Sources
/source/<key>/            what rests on one citation source (13 of them)
/changelog/               grade counts over time
/sitemap.xml              all 557 URLs
/robots.txt               blocks everything while NOINDEX is True
```

**Search is in the masthead on every page**, not just the home page — the
transliteration standard only pays off through search, so a reader landing on a
deep page must be able to look something up without going home first. `/` focuses
it from anywhere.

Slugs come straight from the JSON. They are stable — treat them as permanent
URLs from launch.

---

## 3. Templates needed

1. **entry** — the big one. Header block, badge + chips, prose sections in
   order, attestations table, sources, open questions, investigated claims,
   related links.
2. **hour** — one division: name, gate, population.
3. **roster** — a generic table page; serves the assessors, the hours index, the
   audit index, and later rosters. Build this once.
4. **prose page** — for `pages/*.md`. Straight markdown render.
5. **home** — search + entrances.

Five templates covers the whole site.

---

## 4. The grade and badge system — the signature UI

Every entry carries a **grade**. This is the site's central honesty mechanism
and must be visible on every entry page *and* in every list:

| Grade | Meaning | Suggested treatment |
|---|---|---|
| ● full | multiple attestations across periods | full page, no caveat |
| ◐ partial | attested, thin or single-period | full page, quiet note |
| ○ name-only | a name and a function; all that survives | short page, badge explains why |
| ⚠ audit | attestation not verified — the entry *is* the audit | visually distinct; must not look like a god page |
| ☐ stub | not researched | **must be visibly provisional** |

**Current distribution:** 13 full · 2 partial · 42 name-only · 17 audit · 462 stub (total 536).

Two hard requirements:

- **Stubs and audit entries must never render as though they were finished
  entries.** They are the majority of the corpus. If they look authoritative,
  the site becomes exactly the kind of source this project exists to replace.
- **`investigated_claims` must render inside a visually quarantined block**,
  with its standing notice shown in full, above the content, every time. It is
  never collapsed behind a "read more", never summarised, never styled like body
  prose.

**Badges** (stratum): Old Kingdom · Middle Kingdom · New Kingdom · Late &
Ptolemaic · Greco-Roman · Modern reception. **Chips** (overlay):
attested-name-only · epithet · reclassified · suspected contamination · living
practice · Nubian / Kushite · documentary register.

---

## 5. Search — the requirement that carries the transliteration work

Search must index, for every entry: **display name, headword, every
`also_known_as` variant, and the slug.**

A reader typing **Auset** must land on Isis. **Asar** must land on Osiris.
**Djehuty** must land on Thoth. This is the entire payoff of
`05-TRANSLITERATION.md`, and a search that only matches display names throws it
away.

Client-side is fine — the whole corpus is a few hundred KB of JSON.

---

## 6. What is NOT ready

Be explicit about these so nothing half-built ships:

- **The nome atlas** has no roster yet. 42 nomes with tutelary deities and cult
  centres need assembling. The *data* for a partial atlas exists — assessor home
  towns and entry `cult_centres` fields — so a first version could pin those.
- **`budge-index-candidates.json` must not be published as entries.** ~3,770
  unverified index references. Publishing them would multiply the corpus's
  unsourced fraction sevenfold and destroy the credibility the grade system
  buys. They are a research worklist, not content.
- **Amduat/Gates guardian rosters** are not extracted — the scans are too poor.
  The hours pages will be thin until that is done.
- **Art.** No images yet. Both tracks (public-domain plates, new art) are
  specified in `pages/the-build-brief.md` but nothing has been sourced or
  generated.

---

## 7. Aesthetic

Per `pages/the-build-brief.md`: limestone, ochre, lapis, malachite, carbon
black — the actual pigment set of Egyptian wall painting. The site is **lit**,
except the hours spine, which descends into the Duat and goes dark. Never
papyrus texture, gold gradients, or hieroglyph-shaped Latin lettering.

**Font requirement, test this first:** the transliteration face must render
ꜣ ꜥ ḥ ḫ ẖ š ṯ ḏ correctly. Headwords are broken without it, and headwords are on
every entry page. This is the one technical constraint that can force a redesign
if discovered late.

---

## 8. Build order

1. Font test (§7). Do this before any layout work.
2. Generator skeleton: read `data/entries.json`, emit one page per entry.
3. Entry template with grade/badge rendering (§4).
4. Search (§5).
5. The hours spine and the assessors set-piece — the two features nothing else
   on the web has.
6. Method and audit pages. These are the credibility of the whole thing and are
   cheap to build.
7. Atlas, once the nome roster exists.

---

## 9. The public dataset repo

Ship `data/` plus the docs. Suggested contents: `README.md` (see
`README.md (public readme)` in this folder), `00`–`06`, `ENTRY-FORMAT.md`, `data/`,
`scripts/`, `sources-texts/`.

Licensing: the prose is ours; the underlying primary texts are public domain.
Recommend **CC BY-SA** for the prose and a clear statement that the source texts
are PD. Confirm before publishing.
