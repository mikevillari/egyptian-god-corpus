# Transliteration Standard — the naming contract

Egypt-specific. The yokai corpus had no equivalent problem: a yokai has one
Japanese name, written in kana or kanji, with a settled reading. An Egyptian god
has none of that.

## Why this file exists

Egyptian was written without vowels. **Every vocalized Egyptian divine name in
English is a modern convention, a Greek borrowing, or a guess.** "Osiris" is
Greek; the Egyptian is written *wsjr* and was never pronounced "Osiris" by an
Egyptian. "Amun," "Amon," "Amen," and "Ammon" are the same god. Budge's
Victorian spellings (Asar, Auset, Tehuti) are still in wide popular circulation
and are Egyptologically obsolete — but they are also the forms much of the
audience will search for.

A reference that does not decide this up front produces 497 entries nobody can
find.

## The standard

Each entry's title line carries three things, in this order:

```
# Osiris (wsjr) — lord of the dead
```

1. **Display name** — the conventional English form, normally the Greek-derived
   one where it exists (Osiris, Isis, Horus, Thoth, Anubis). This is the H1, the
   URL slug, and the search target. Familiarity wins here; this is the reader's
   door.
2. **Headword** — the Egyptological transliteration in italics and lower case
   (*wsjr*, *ꜣst*, *ḥr*, *ḏḥwty*, *jnpw*). This is the scholarly anchor and the
   thing that makes two spellings provably the same god.
3. **Epithet** — the one-line characterization, same function as the yokai
   corpus's epithet line.

Then, immediately below, an **Also known as** line listing every variant a
reader might arrive with — Greek, Coptic where it survives, Budge-era, common
misspellings, and revival-community forms:

```
**Also known as:** Asar, Ausar, Usir, Wesir (Budge-era and revival forms);
Ⲟⲩⲥⲓⲣⲉ (Coptic)
```

## Rules

1. **Transliteration characters.** Use the standard Egyptological set — ꜣ, ꜥ, j,
   y, w, b, p, f, m, n, r, h, ḥ, ḫ, ẖ, z, s, š, q, k, g, t, ṯ, d, ḏ. Do not
   substitute ASCII lookalikes; the site ships a font that renders them.
2. **No invented vowels in the headword.** *ḏḥwty*, never *Djehuty*, in the
   headword slot. Djehuty is fine as an *Also known as* variant — it is a real
   convention, just a vocalized one.
3. **Greek forms are labelled as Greek.** Where the display name is a Greek
   borrowing, the entry says so once, plainly. This is a recurring, genuinely
   interesting fact, not a footnote: the names most readers know are the names
   Greeks gave.
4. **Budge-era forms are never the display name** but are always in the variants
   line, because search traffic depends on them and because pretending they
   don't exist is dishonest about the tradition's reception history.
5. **Every variant is searchable.** The site's search indexes display name,
   headword, and every *Also known as* form. A reader typing "Auset" lands on
   Isis. This is the functional payoff of the whole file.
6. **Redirects, not duplicates.** When research shows two census names are one
   god under different spellings, merge per the duplicate procedure and keep the
   loser as a variant, never as a stub entry.
7. **Uncertainty is stated.** Where the vocalization is genuinely disputed or the
   name is known only from a damaged text, the entry says so in prose rather
   than picking silently.

## The epithet trap

Egyptian gods accumulate epithets that later texts treat as separate deities —
this is precisely why Leitz's lexicon runs to ~56,000 names. Many census entries,
especially in the "lesser-known" band, will turn out to be **epithets of major
gods rather than independent deities.** That verdict is a legitimate research
outcome, recorded in the entry, and it is one of the four verdicts in
`data/provenance-audit.md`. Do not resolve it by guesswork; resolve it by finding
the text where the epithet is applied.


## Budge-to-modern equivalences, recovered from the stub sweep

**Source: the `collision` verdicts in `data/stub-triage.json`** (C338/C339). When a census
name scored its hits on a *different* string, that string was usually the same god under
Budge's transliteration conventions. The list is evidence, not a theory:

| Census (modern) | Budge writes | The mapping |
|---|---|---|
| Wepwawet | **Ap-uat** | **`Ap-` = `Wep-`** |
| Sopdu | **Sept / Septu** | final **`-du` = `-tu`** (voiced/unvoiced) |
| Buchis | **Bakha** | — |
| Meret | **Mert** | Check the scene. The jubilee singer and Meretseger have distinct evidence. |
| Unnit | **ennit** | **`u-` = `e-`** |
| Temet | **Tamat** | vowel colour |
| Tatenen | **Ta-Tenen / Tanen** | Budge hyphenates; also contracts |

**A spelling match is a lead.** Check the subject, the context and the date.

- [Imentet](entries/imentet.md) can be a place or a person. In PT 254 the Beautiful West speaks to the king. Direction alone proves little.
- [Sebeg](entries/sebeg.md) is *sbg*, Mercury in the astronomical lists. *Sebek* is a spelling for Sobek.
- [Iat](entries/iat.md) appears as *’iȝ.t* in Mercer, PT 211 §131d. Look for the nurse. The ordinary word for body in Budge is a separate search result.
- [Sopdet](entries/sopdet.md) appears as *Sothis* in Mercer and as *spdt* in the astronomical catalogues. Compare PT 442 §822 with the spelling *Śȝḥ* for [Sah](entries/sah.md) at §819.
- Preserve sight of dots, spaces and hyphens in the original. *Khenti - Qerer* and *Ba - Rā* on Budge II p. 317 are numbered labels. The index alone cannot supply their context.
- The proposed equivalence of Djefa with *tchefa* has been withdrawn. Food terms found in a spell cannot establish a divine name on their own (C382).

### The `-it` rule for city goddesses

Budge states it directly: "the cities **An**, and **Apt**, and **Behutet**, etc., possessed
**goddesses of the city** which were called **Anit**, and **Apit**, and **Behutit**"
[budge-1904]. He applies it to reject a folk etymology for **Unnut**, following Brugsch:
she is the goddess of **Unnu** (Hermopolis), not a female hare-god.

**Consequence for the census:** a name of the form *toponym + feminine ending* tells you the
**town**, not the deity. Such a name is not evidence of a distinct personality. See C343 and
[anit](entries/anit.md).
