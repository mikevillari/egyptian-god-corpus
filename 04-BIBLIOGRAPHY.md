# Bibliography — citation keys and sourcing tiers

Every factual claim in an entry carries a bracketed citation key. The build
pipeline consumes these keys, and the site generates a page per key showing
exactly which claims rest on it. The Sources page is built from this file plus
each entry's own Sources block.

## Key format

Keys are **author-year** for published works — `budge-1895`, `sethe-1908`.
Locus keys use the corpus abbreviation and a number: `pt-###` for Pyramid Text
utterances, `ct-###` for Coffin Texts, `bd-###` for Book of the Dead spells,
`amduat-h##` for Amduat hours, `gates-##` for gates. `wp-<slug>` marks the
aggregate list, which is sufficient for the census and never for attestation.

> **Nothing in this section is a live key.** The forms above are the naming
> pattern, described rather than shown in brackets, so a reader — or a script
> scanning for `[key]` shapes — cannot mistake an example for a citation. Live
> keys appear only in the tables below and in entries.

---

## The Budge problem — read before citing him

E. A. Wallis Budge (1857–1934) published prolifically, and because he died in
1934 his work is public domain and everywhere online. He is also, by modern
Egyptological standards, **substantially unreliable**: his translations predate
major advances in the grammar, and his popular books carry readings that
specialists abandoned long ago.

This produces the central methodological hazard of the project: **in Egyptology,
public-domain availability and scholarly reliability run in opposite
directions.** The freely reproducible sources are the oldest and worst; the
accurate ones are in copyright.

**The rule:** use Budge for *transcribed name lists and reproduced plates* —
where he is copying a wall, he is a competent copyist — and use modern
scholarship for *meanings, etymologies, and interpretation*. Never let a Budge
translation stand as the sole support for a claim about what a text *means*.
Where an entry relies on Budge for anything beyond a name, say so in the text.

The same caution applies in lesser degree to every pre-1930 Egyptologist here.

---

## Tier A — primary sources

| Key | Work | PD? |
|---|---|---|
| `[sethe-1908]` | Sethe, *Die altägyptischen Pyramidentexte* (1908–22) | ✅ |
| `[naville-1886]` | Naville, *Das aegyptische Todtenbuch* (1886) | ✅ |
| `[budge-1895]` | Budge, *The Book of the Dead: The Papyrus of Ani* (1895) | ✅ |
| `[renouf-1904]` | Renouf & Naville, *The Egyptian Book of the Dead* (1904) | ✅ |
| `[budge-1905]` | Budge, *The Egyptian Heaven and Hell* Vol. I (1905) — the Book of Am-Tuat | ✅ |
| `[budge-1905b]` | Budge, *The Egyptian Heaven and Hell* Vol. II (1905) — short-form Am-Tuat + the Book of Gates | ✅ |
| `[budge-1904]` | Budge, *The Gods of the Egyptians* (1904), 2 vols — the largest public-domain name catalogue | ✅ |
| `[lanzone-1881]` | Lanzone, *Dizionario di Mitologia Egizia* (1881–86) — illustrated dictionary of deities, Italian. Scan located; OCR unusable, plates only | ✅ image work required |
| `[budge-1920]` | Budge, *An Egyptian Hieroglyphic Dictionary* (1920), 2 vols | ✅ not yet obtained |
| `[naville-1875]` | Naville, *La litanie du soleil* (1875) — the 75 forms of Ra | ✅ |
| `[herodotus-ii]` | Herodotus, *An Account of Egypt* (= *Histories* II), trans. **G. C. Macaulay** | ✅ |
| `[herodotus-iii]` | Herodotus, *The History* **Book III (Thaleia)**, trans. G. C. Macaulay — Apis markings, Cambyses, the oracle | ✅ |
| `[plutarch-iside]` | Plutarch, *De Iside et Osiride*, trans. King (1908) | ✅ |
| `[breasted-1906]` | Breasted, *Ancient Records of Egypt* (1906) | ✅ |
| `[mercer-1952]` | Mercer, *The Pyramid Texts in Translation and Commentary* (1952) — full translation, Sethe § numbers. **PD via non-renewal**: Stanford renewal DB searched 2026-07-31, zero records for title or author | ✅ |
| `[debuck-1935]` | de Buck, *The Egyptian Coffin Texts* (1935–61) | ❌ cite only |
| `[faulkner-1969]` | Faulkner, *The Ancient Egyptian Pyramid Texts* (1969) | ❌ cite only |
| `[faulkner-1973]` | Faulkner, *The Ancient Egyptian Coffin Texts* (1973–78) | ❌ cite only |
| `[allen-2005]` | Allen, *The Ancient Egyptian Pyramid Texts* (2005) | ❌ cite only |

## Tier B — modern scholarship (cite, cross-check, never copy)

| Key | Work |
|---|---|
| `[wilkinson-2003]` | Wilkinson, *The Complete Gods and Goddesses of Ancient Egypt* |
| `[hornung]` | Hornung, *Conceptions of God in Ancient Egypt*; *The Ancient Egyptian Books of the Afterlife* |
| `[lgg]` | Leitz (ed.), *Lexikon der ägyptischen Götter und Götterbezeichnungen* — ~56,000 divine names and epithets; the field's reference roster, in copyright, consulted never copied |
| `[hart-2005]` | Hart, *The Routledge Dictionary of Egyptian Gods and Goddesses* — the census list's own most-used source |
| `[tmp]` | Theban Mapping Project — tomb architecture and locations |

## Tier C — aggregate lists (census only)

`[wp-<slug>]` — English Wikipedia. Sufficient to establish that a name is *in
circulation*; never sufficient to establish that it is *attested*.

---

## Excluded everywhere

Per 00-README rule 3, these are never cited and never used as a research route:

**godchecker.com** · **seshkemet.weebly.com** · **touregypt.net** ·
**ancientegyptonline.co.uk** · any "virtual classroom" or student-project page ·
any modern esoteric or Kemetic-revival site presented as a source for *ancient*
practice (such sites are legitimate primary sources for **modern** practice, and
are cited as such, dated, when an entry discusses revival).

Where one of these is the only support a name has, the name goes to
`data/provenance-audit.md` and gets an audit-verdict entry.

## `[petrie-1895]` — Petrie, *Egyptian Tales, Translated from the Papyri*, first series (1895)

Public domain. Archived at `sources-texts/petrie-1895-egyptian-tales-westcar-ocr.txt`
(Google scan via the Internet Archive, identifier `egyptiantalestr01petrgoog`), fetched
2026-07-29 and content-verified before archiving.

Petrie's English rendering of the **Westcar Papyrus** ("Tales of the Magicians"),
among others. **The reason it was fetched:** the birth narrative of the three future
kings was previously available here only at second hand through Budge, and it is the
principal attestation for four deities at once — Meskhenet, Heqet, Khnum, and the
Isis–Nephthys pairing at a delivery.

Petrie transliterates the participants as **Isis, Nebhat, Meskhent, Hakt and Khnumu**.

Caveats: this is a literary translation of a **Middle Kingdom story** preserved in a
Hyksos-period copy, not a ritual or theological text. It shows what the gods were
imagined doing in a tale told for pleasure, which is a different kind of evidence from
a Pyramid Text — valuable, and not to be cited as cult practice. Petrie's
transliterations are his own and predate modern conventions.

## `[mariette-1882]` — Mariette, *Le Sérapéum de Memphis* (1882)

Public domain. Archived at `sources-texts/mariette-1882-serapeum-de-memphis-fr-ocr.txt`
(Google scan via the Internet Archive, identifier `lesrapumdememph00marigoog`), fetched
2026-07-29 and content-verified before archiving — 549 occurrences of *Apis*, 203 of
*Sérapéum*, 157 of *stèle*.

Mariette's excavation report on the **Serapeum at Saqqara**, the burial complex of the
Apis bulls. **The reason it was fetched:** `apis.md` and `serapis.md` were built almost
entirely on classical authors — Herodotus, Aelian, Pliny, Strabo, Diodorus — who are
good on procedure and unreliable on meaning. This is the Egyptian-side and
archaeological evidence.

**In French**, and the OCR is poor in places (the Google header itself reads "thaï was
prcscrvod for générations"). Quotations must be checked against the scan.

Mariette is unusually careful about the limits of his own results: he states that the
sixty-four Apis bulls he recovered are "**not** the number that existed," that his
classification is "neither definitive nor absolute," and that some burials may have
vanished or escaped him entirely.
