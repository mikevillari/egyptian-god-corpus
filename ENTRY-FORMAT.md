# Entry Format — the delivery contract

How every deity file in `entries/` is built. This is the format the site
generator consumes and the public repo publishes. Read with
`06-EDITORIAL-STANDARD.md` (voice) and `05-TRANSLITERATION.md` (naming).

The format has one governing aim: **a researcher should be able to see, in
seconds, what is attested, by whom, when, and how confident anyone should be.**
Everything below serves that.

---

## The six research grades

Every entry declares its grade in the Status line. This is the honest core of
the format — it is what lets six hundred entries coexist without the thin ones
poisoning the rich ones.

| Grade | Means | Length |
|---|---|---|
| **● full** | Multiple primary attestations across periods; myth, cult, and iconography all documented | 800–2500 words |
| **◐ partial** | Genuinely attested, but the record is thin or single-period | 200–800 words |
| **○ name-only** | The verified evidence supports a name or a limited role | 50–150 words, and it says so |
| **⚠ audit** | Attestation could not be verified — a contamination-register entry. The *entry is the audit*: what was searched, what was found, the verdict | 100–300 words |
| **☐ stub** | Unverified claim. The `searched-not-found` chip marks a documented search without a secure identification. **Do not cite** | search record |
| **⧉ duplicate** (written `⧉ duplicate` or `⧉ roster`) | A spelling variant, or a roster member treated on its group page, that points at the entry where the name is actually handled. The title-line epithet reads `see X`; the machine layer records the grade as `duplicate` | a few lines |

**Never upgrade a grade by writing more.** A grade rises only when a new
attestation is found. This is the rule that stops the corpus drifting into
invention.

---

## File anatomy

Filename: the slug of the display name, kebab-case — `osiris.md`, `sobek.md`.

### 1. Title line

```markdown
# Osiris (wsjr) — lord of the dead and judge of the west
```

Display name, headword in parentheses (italicised on render), em dash, epithet.
Per `05-TRANSLITERATION.md`: display name is the conventional/Greek form,
headword is the Egyptological transliteration.

### 2. The header block

Fixed field order. Omit a field entirely if it does not apply — never write
"unknown" or "n/a"; absence is itself information, and the generator renders
only what is present.

```markdown
**Status:** ● full (2026-07-28) · **Badge:** Old Kingdom · **Chips:** living practice
**Also known as:** Asar, Ausar, Usir, Wesir (Budge-era and revival forms); Ⲟⲩⲥⲓⲣⲉ (Coptic)
**Domains:** death, resurrection, kingship, fertility, the flood
**Cult centres:** Abydos (Upper Egypt, nome 8) · Busiris (Lower Egypt, nome 9)
**Iconography:** mummiform body; atef crown; crook and flail; green or black skin
**Family:** son of Geb and Nut · brother of Set, Isis, Nephthys · consort of Isis · father of Horus
**Related:** [isis](isis.md) · [set](set.md) · [horus](horus.md) · [anubis](anubis.md)
```

- **Badge** — one of the six strata from `pages/the-build-brief.md`, set by the
  *earliest* corpus the deity is attested in, never by prominence.
- **Chips** — zero or more overlays (`attested-name-only`, `epithet`,
  `suspected contamination`, `living practice`, `Nubian / Kushite`,
  `documentary register`).
- **Cult centres** — always with nome number where known. This is what
  populates the atlas; it is the field most worth getting right.

### 3. Display sections

In this order. Omit any section with nothing attested to put in it — an absent
section is honest; a padded one is not.

| Section | What goes in it |
|---|---|
| `## Overview` | Two or three paragraphs. What a reader needs if they read nothing else. |
| `## Attestation history` | **The distinctive section.** Where the god first appears and how the record changes across the strata — Pyramid Texts → Coffin Texts → Book of the Dead → temple period → classical witnesses. This is where period discipline (`06` rule 9) lives. |
| `## What the texts say` | The myths and functions, per source and period. Sub-headed by episode where the material is large. |
| `## Iconography` | How to recognise the god in an image: crown, headdress, animal, colour, posture, held objects — and how these change over time. Written so a reader can identify a wall relief. |
| `## Cult and practice` | Temples, festivals, priesthood, offerings, what people actually did. Dated. |
| `## Local variation` | Where the god differs by nome or period. Per `00` rule 1, variation is the product. |
| `## Reception` | Greek interpretation, Roman spread, Victorian rediscovery, modern revival and pop culture — dated and labelled as reception, never blended into the ancient record. |

### 3b. `## Investigated claims` — the working section

Where a figure cannot yet be supported from a dated primary text or modern
scholarship, the entry may carry an **Investigated claims** section. This is the
one place in the corpus where material that has not been verified against a
high-tier source is allowed to appear.

It exists because the alternative — an empty page — serves nobody. A reader who
has encountered a name elsewhere deserves to know what is circulating about it,
what it plausibly connects to, and what would settle the question. That is
useful. It is simply not the same thing as attestation, and the format keeps
the two visibly apart.

**Every such section opens with this notice, verbatim, before any other text:**

```markdown
## Investigated claims

> **Working material — not established fact.** This section records claims and
> working hypotheses that have not yet been confirmed against a dated primary
> source or peer-reviewed scholarship. It is provided to show the current state
> of an open investigation, and it is expected to change: statements here may be
> revised, reattributed, or withdrawn entirely as research proceeds. Nothing in
> this section should be cited as established, and it carries none of the
> authority of the attested sections above. Where a claim is later confirmed, it
> moves out of this section and into the entry proper with its citation.
```

Rules for the body:

1. **Attribute every claim to whoever is making it.** "Aggregate lists describe
   him as…", "the name is commonly grouped with…", "one reading of the epithet
   would suggest…". Never a bare assertion.
2. **Mark reasoning as reasoning.** Where the text infers rather than reports,
   say so: "this would be consistent with…", "if the reading is correct, then…".
   Inference is welcome here — disguised inference is not.
3. **End with what would settle it.** Each claim, or the section as a whole,
   closes with the specific check that would confirm or kill it: a corpus to
   search, a spell list to consult, a reference work to open. This is what makes
   the section a research instrument rather than filler.
4. **Nothing here feeds the machine layer as fact.** In JSON these claims are
   carried under `investigated_claims`, never merged into `attestations`.
5. **It never raises the grade.** An entry with a rich Investigated claims
   section and no primary attestation is still ○ name-only or ☐ stub. Only
   attestation moves a grade.

### 4. Apparatus (never display prose)

```markdown
---

## Primary attestations

| Source | Locus | Attests |
|---|---|---|
| `[sethe-1908]` | Pyramid Texts, Unas | earliest royal funerary role |
| `[budge-1901]` | BD 125 | presides over the judgment hall |

## Sources
- `[budge-1901]` — Budge, *Egyptian Literature* (1901). Public domain. See the Budge caveat in `04-BIBLIOGRAPHY.md`.

## Open threads
- Get exact Pyramid Text utterance numbers for the earliest attestation.

## Art notes
- Historical plate: Papyrus of Ani judgment vignette.
- New art: mummiform, atef crown, green skin. No invented attributes.
```

**Primary attestations is the table that makes this a research reference rather
than a retelling.** Source key, exact locus (spell number, plate, sheet), and
what that locus actually supports. If a claim in the display prose is not
traceable to a row here or to an inline citation key, it does not belong in the
entry.

---

## The machine layer (for the public repo)

Each entry has a JSON twin generated from the markdown — `data/entries/<slug>.json`,
conforming to `data/entry-schema.json`. The markdown is the source of truth;
the JSON is derived and must never be hand-edited.

The JSON carries every header field, the grade, the badge and chips, the
attestation table as structured rows, and the prose as sectioned markdown. That
is what makes the repo usable by anyone else — a researcher can query "every
deity first attested in the Coffin Texts with a cult centre in Lower Egypt"
without parsing prose.

---

## Worked examples

- `entries/osiris.md` — grade ● full
- `entries/ammit.md` — grade ◐ partial
- `entries/aat.md` — grade ○ name-only (what a thin entry looks like done right)
- `entries/aby.md` — grade ⚠ audit (a contamination-register verdict)

Read those four before writing a new entry. They define the format more
precisely than this file does.
