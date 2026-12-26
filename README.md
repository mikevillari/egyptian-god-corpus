# The Egyptian God Corpus

A verifiable reference to the named deities, demons, and funerary beings of
ancient Egypt — built so that every claim can be traced to a dated source, and
so that the gaps are as visible as the content.

## What makes this different

Most online pantheon references present every name with equal confidence. That
is not possible honestly, because the evidence is wildly uneven: some gods have
three thousand years of attestation across a dozen corpora, and some are a name
in a spell list and nothing else.

So every entry here declares a **research grade**:

| Grade | Meaning | Count |
|---|---|---|
| ● full | multiple attestations across periods | 55 |
| ◐ partial | genuinely attested, thin or single-period | 98 |
| ○ name-only | limited evidence for a name or role | 86 |
| ⚠ audit | attestation could not be verified — the entry *is* the audit | 51 |
| ☐ stub | unverified after a documented search, **do not cite** | 240 |
| ⧉ duplicate | a spelling variant or roster member that points at the entry where the name is treated | 71 |

(601 entries in all. Counts are regenerated into `data/entries.json` on every build;
the numbers here are as of 2026-12-25.)

**A grade rises only when a new attestation is found — never by writing more.**

## The sourcing rules

1. **Attribution claims, not truth claims.** Egyptian religion is three
   millennia of local theologies that contradict each other. Osiris at Abydos is
   not Osiris at Busiris. We record what a *text* says, from a place, in a
   period.
2. **Tiers.** Dated primary sources; modern scholarship (cited, never copied);
   aggregate lists (census use only, never sufficient alone).
3. **Excluded sources.** Content-farm and self-published pantheon sites are
   never cited and never used as a research route. Where a name's only support
   was one of those, it goes to the audit register.
4. **The Budge problem.** In Egyptology, public-domain availability and
   scholarly reliability run in opposite directions: Budge (d. 1934) is free and
   everywhere and Egyptologically obsolete, while the accurate translations are
   in copyright. Our rule: use Budge for **transcribed name lists and plates**,
   where he is a competent copyist, and never as sole support for what a text
   *means*.

## Two kinds of content, never mixed

- **`attestations`** give the source, location and specific claim supported.
  Check the grade, date and qualifications before citing a row.
- **`investigated_claims`** — working material that has *not* been confirmed.
  Provided so an open investigation is visible rather than hidden. **Not
  citable**, expected to change, and never merged into `attestations`. Every
  such section opens with a standing notice saying so.

## What's in here

```
data/entries.json          all entries, one file
data/entries/<slug>.json   one entry each
data/master-index.json     the 497-name census
data/assessors-merged.json the 42 Assessors of Maat (BD 125)
data/amduat-hours.json     the 12 divisions of the night
data/book-of-gates.json    the gates
data/audit-verdicts.json   resolved contamination verdicts
data/provenance-audit.md   the contamination register
entries/                   the markdown source of truth
retellings/                the popular-register retellings shown above ● / ◐ entries
pages/                     thematic essays and group pages (the Ennead, the hours, the gates)
scripts/                   every extractor; all output is reproducible
sources-texts/             archived public-domain source texts
```

Edit the Markdown in `entries/` and `retellings/`, then run
`python3 scripts/build-json.py` to regenerate `data/entries.json` and
`data/entries/*.json`. The [illustration guide](VISUAL-ASSETS.md) links
the new artwork to its sources and explains which entries have no portrait.

## Building and checking the reference

```bash
python3 scripts/build-json.py
python3 scripts/check-assets.py
python3 site/build.py
python3 scripts/check-sources.py
python3 scripts/check-links.py
python3 scripts/smoke-test.py
```

The static site is written to `site/dist.nosync/`.

## Reproducing the data

```bash
python3 scripts/build-census.py data/wikipedia-list-raw.json data/master-index.json
python3 scripts/render-index.py
python3 scripts/extract-assessors.py
python3 scripts/extract-assessor-names.py sources-texts/budge-1904-gods-of-the-egyptians-vol1-ocr.txt
python3 scripts/merge-assessors.py
python3 scripts/extract-amduat.py sources-texts/budge-1905-am-tuat-vol1-ocr.txt
python3 scripts/extract-gates.py sources-texts/budge-1905-book-of-gates-vol2-ocr.txt
python3 scripts/generate-audit-entries.py
python3 scripts/generate-entries.py --stubs
python3 scripts/build-json.py
```

Every extractor states its source, its licence, and whether its output needs
verification. OCR-derived files carry `requires_verification: true` and must not
be cited as attestations.

## Known limits

- **240 entries remain unverified.** Each has a search record. A new spelling,
  edition or object may change the result. These entries should not be cited as
  evidence for a deity.
- **OCR.** Several rosters were extracted from scans of century-old print.
  Diacritics are frequently mangled. Anything marked `requires_verification`
  needs checking against page images.
- **No published roster of "the ~1,500 known deities" exists.** That figure is
  an estimate of scale. The comprehensive index (Leitz's *LGG*) is in copyright
  and library-only. Our census covers 497 names; one public-domain index alone
  yields ~3,770 name candidates, of which only 98 are on it.

## Licence

Prose and structured data: **CC BY-SA 4.0** — see [LICENSE](LICENSE).
Underlying primary texts: **public domain** — Budge, Sethe, Naville, Herodotus,
Plutarch and others; dates and public-domain status are documented per source
in `04-BIBLIOGRAPHY.md` and in the LICENSE.
