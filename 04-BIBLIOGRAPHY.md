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
| `[budge-1905-gates]` | Budge, *The Egyptian Heaven and Hell* Vol. II (1905) — short-form Am-Tuat + the Book of Gates. Archived as `sources-texts/budge-1905-book-of-gates-vol2-ocr.txt`. (Formerly keyed `budge-1905b`; that form is retired.) | ✅ |
| `[budge-1906]` | Budge, *The Egyptian Heaven and Hell* Vol. I, 1906 printing — an **alternative scan** of the Am-Tuat volume, kept under its own key because entries use it to confirm readings independently of the 1905 OCR. Archived as `sources-texts/budge-1906-egyptian-heaven-and-hell-vol1-alt-scan.txt` | ✅ |
| `[budge-1901]` | Budge, *The Book of the Dead*, English translation of the Theban Recension (1901) — used chiefly for BD 125 and the Negative Confession. Two archived extracts carry this key: `sources-texts/budge-1901-bd125-negative-confession.txt` (the first twenty-five declarations, as printed in the 1901 *Egyptian Literature* anthology) and `sources-texts/budge-1901-book-of-the-dead-vol3-english.txt` | ✅ |
| `[budge-1901v3]` | Budge, *The Book of the Dead* (1901), **Vol. III** specifically — chapters CXLVI onward, including CLXVIII (the gods of the Qererts). Same archived file as above; the key is kept where an entry needs the volume pinned | ✅ |
| `[budge-1914]` | Budge, *The Literature of the Ancient Egyptians* (1914). Archived as `sources-texts/budge-1914-literature-of-the-ancient-egyptians.txt` | ✅ |
| `[breasted-1912]` | Breasted, *Development of Religion and Thought in Ancient Egypt* (1912) — quotes the Pyramid Texts extensively in English, and is the practical substitute for Sethe where the OCR of the hieroglyphic volumes is unusable. Archived as `sources-texts/breasted-1912-development-of-religion-and-thought.txt` | ✅ |
| `[maspero-1894]` | Maspero, *Les inscriptions des pyramides de Saqqarah* (1894) — the edition Budge cites for his Unas / Teta / Pepi line numbers. French. Archived as `sources-texts/maspero-1894-inscriptions-pyramides-saqqarah-fr.txt` | ✅ |
| `[maspero-1912]` | Maspero, *Hymne au Nil* (1912 edition) — the Sallier II / Anastasi VII hymn with commentary. French. Archived as `sources-texts/maspero-1912-hymne-au-nil-fr.txt` | ✅ |
| `[petrie-1895b]` | Petrie, *Egyptian Tales, Translated from the Papyri*, **second series** (XVIIIth to XIXth Dynasty), trans. Griffith (1895) — the Tale of the Two Brothers and the Doomed Prince. Archived as `sources-texts/petrie-1895-egyptian-tales-second-series-griffith.txt` | ✅ |
| `[budge-1904]` | Budge, *The Gods of the Egyptians* (1904), 2 vols — the largest public-domain name catalogue | ✅ |
| `[lanzone-1881]` | Lanzone, *Dizionario di Mitologia Egizia* (1881–86) — illustrated dictionary of deities, Italian. Scan located; OCR unusable, plates only | ✅ image work required |
| `[budge-1920]` | Budge, *An Egyptian Hieroglyphic Dictionary* (1920), 2 vols | ✅ not yet obtained |
| `[naville-1875]` | Naville, *La litanie du soleil* (1875) — the 75 forms of Ra | ✅ |
| `[herodotus-ii]` | Herodotus, *An Account of Egypt* (= *Histories* II), trans. **G. C. Macaulay** | ✅ |
| `[herodotus-iii]` | Herodotus, *The History* **Book III (Thaleia)**, trans. G. C. Macaulay — Apis markings, Cambyses, the oracle | ✅ |
| `[plutarch-iside]` | Plutarch, *De Iside et Osiride*, trans. King (1908) | ✅ |
| `[plutarch-babbitt]` | Plutarch, *Isis and Osiris*, trans. F. C. Babbitt, §19 in the local extract and [§68, 378C](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Plutarch/Moralia/Isis_and_Osiris%2A/E.html#68) in part 5 of the online edition. The local file contains overlapping extracts and stops in part 3. | Partial |
| `[breasted-1906]` | Breasted, *Ancient Records of Egypt* (1906) | ✅ |
| `[mercer-1952]` | Mercer, *The Pyramid Texts in Translation and Commentary* (1952) — full translation, Sethe § numbers. **PD via non-renewal**: Stanford renewal DB searched 2026-07-31, zero records for title or author | ✅ |
| `[strabo-17]` | Strabo, [*Geography* 17.1.47](https://beta.perseus.tufts.edu/urn%3Acts%3AgreekLit%3Atlg0099.tlg001.perseus-eng4/section%3A17.1.47/), trans. H. C. Hamilton and W. Falconer (1854–57), Latopolis clause. | Latopolis excerpt |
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
| `[aea-glossary]` | Ancient Egyptian Astronomy, [Glossary](https://aea.physics.mcmaster.ca/index.php/en/reference/glossary2), Orion and Sah or Sahu. |
| `[ucl-bd125b]` | UCL, Digital Egypt for Universities, [Book of the Dead, chapter 125B](https://www.ucl.ac.uk/museums-static/digitalegypt/literature/religious/bd125b.html), comparison of Maiherperi and Cairo 2512. |
| `[aea-kv9]` | Ancient Egyptian Astronomy, [tomb of Ramesses V and VI](https://aea.physics.mcmaster.ca/index.php/en/database/ars/ar3-type-menu/tomb-of-rameses-v-vi-pillared-chamber-f-south), KV 9, pillared chamber F, south, row IP1. |
| `[aea-ramesseum]` | Ancient Egyptian Astronomy, [Ramesseum](https://aea.physics.mcmaster.ca/index.php/en/database/ars/ar1-type-menu/ramesseum-second-hypostyle-hall), second hypostyle hall, rows 36 and IP1. |
| `[aea-senenmut]` | Ancient Egyptian Astronomy, [tomb of Senenmut](https://aea.physics.mcmaster.ca/index.php/en/database/ars/ar1-type-menu/tomb-of-senenmut), TT 353, astronomical ceiling, rows 32, 33, 35, 36 and IP1. |
| `[alliot-1937]` | Maurice Alliot, [Un nouvel exemple de vizir divinisé dans l’Égypte ancienne](https://www.persee.fr/doc/bifao_0255-0962_1937_num_37_1_1991), *BIFAO* 37 (1937), 93–160, especially p. 93. |
| `[bermudez-2022]` | Marta Bermúdez Cordero, [La «devoradora»](https://doi.org/10.15366/cupauam2022.48.1.004), *CuPAUAM* 48.1 (2022), fig. 3.4. Dates the Kerasher roll via sheet EA 9995/4. |
| `[bm-hieroglyphs]` | British Museum, [*Hieroglyphs: unlocking ancient Egypt*](https://www.britishmuseum.org/sites/default/files/2022-10/Hieroglyphs_unlocking_ancient_Egypt_large_print_guide_The_British_Museum_2.pdf#page=16), large print guide (2022), p. 16, on Hermes and Thoth. |
| `[cariddi-2018]` | Ilaria Cariddi, [Reinventing the Afterlife](https://doi.org/10.2307/j.ctvdf0j5w.15) (2018), opening discussion of BD 17b and figs. 1–5. |
| `[cdli-ea23]` | Cuneiform Digital Library Initiative, [EA 023, P270896](https://cdli.earth/artifacts/270896), British Museum 29793, excavated at Amarna. |
| `[cincotti-2022]` | Silvana Cincotti, Simon Connor and Hourig Sourouzian, [Amun, Mut and… Ramesses II?](https://doi.org/10.29353/rime.2022.4451), *Rivista del Museo Egizio* 6 (2022), discussion at note 63. |
| `[claremont-asclepius]` | Marvin W. Meyer, [Asclepius 21–29](https://ccdl.claremont.edu/digital/api/collection/cce/id/257/download), *The Coptic Encyclopedia*, 284a–285a, on Nag Hammadi Codex VI, tractate 8. |
| `[collombert-coulon-2000]` | Philippe Collombert and Laurent Coulon, [Les dieux contre la mer](https://www.hisoma.mom.fr/sites/hisoma.mom.fr/files/annuaire-du-personnel/coulon-laurent/2000_Collombert_Coulon_BIFAO%20100_SD.pdf), *BIFAO* 100 (2000), 193–242. Edition of pBN 202 and discussion of pAmherst IX. |
| `[dils-2024]` | Peter Dils, [Metternichstele](https://sae.saw-leipzig.de/de/dokumente/metternichstele?version=63), *Science in Ancient Egypt*, version 63 (2024), Met 50.85, spells 8 and 14 and the royal names. |
| `[dosoo-2022]` | Korshi Dosoo, [Living Death and Deading Life](https://www.academia.edu/88932270/Living_Death_and_Deading_Life_Animal_Mummies_in_Graeco_Egyptian_Ritual), in *Magikon zōon* (2022), p. 345, note e, on the Nile perch and Neith. |
| `[gracia-2024]` | Carlos Gracia Zamacona, [*Los Textos de los Ataúdes del Egipto antiguo*](https://www.sbl-site.org/wp-content/uploads/2024/11/9781628375602_OA.pdf#page=96) (2024), reading of CT 335, vol. IV, 311c–316a. |
| `[kamrin-2017]` | Janice Kamrin, [Telling Time in Ancient Egypt](https://www.metmuseum.org/essays/telling-time-in-ancient-egypt), The Metropolitan Museum of Art (2017), calendar and rising of Sopdet. |
| `[louvre-lates]` | Musée du Louvre, [fish mummy AF 13022](https://collections.louvre.fr/en/ark:/53355/cl010024312), Late Period by style. The catalogue flags the provenance as uncertain. |
| `[louvre-meretseger]` | Musée du Louvre, [stela fragment E 16366](https://collections.louvre.fr/ark:/53355/cl010024549), Ramesside by excavation context, Deir el-Medina. |
| `[louvre-taremetenbastet]` | Musée du Louvre, Taremetenbastet’s Late Period canopic jars, [E 18868](https://collections.louvre.fr/en/ark:/53355/cl010003976), [E 18869](https://collections.louvre.fr/ark:/53355/cl010003975), [E 18870](https://collections.louvre.fr/ark:/53355/cl010004068), [E 18871](https://collections.louvre.fr/ark:/53355/cl010004278). |
| `[met-amenopet]` | The Metropolitan Museum of Art, [statuette of Amenopet naming Amenirdis, 10.184.2](https://www.metmuseum.org/art/collection/search/570693), sides of the base, ca. 800–595 BCE. |
| `[met-harpokrates]` | The Metropolitan Museum of Art, [Harpokrates in double crown, 10.130.1317](https://www.metmuseum.org/art/collection/search/570690), Late Period–Ptolemaic Period, 664–30 BCE. |
| `[met-ankhshepenwepet]` | The Metropolitan Museum of Art, [dummy canopic jar of Ankhshepenwepet, 25.3.205c](https://www.metmuseum.org/art/collection/search/576909), Deir el-Bahri, ca. 721–664 BCE. |
| `[met-henettawy]` | The Metropolitan Museum of Art, [mummy board of Henettawy, 25.3.6](https://www.metmuseum.org/art/collection/search/551138), inner face, Dynasty 21. |
| `[met-jubilee]` | The Metropolitan Museum of Art, [Scenes from a King’s Thirty-Year Jubilee, 09.180.18](https://www.metmuseum.org/art/collection/search/543994), Dynasty 4. |
| `[met-meretseger]` | The Metropolitan Museum of Art, [limestone sketch for a Mereseger stela, 09.184.705](https://www.metmuseum.org/art/collection/search/561347), ca. 1300–1200 BCE. |
| `[met-metternich]` | The Metropolitan Museum of Art, [Magical Stela with Horus the Child, 50.85](https://www.metmuseum.org/art/collection/search/546037), reign of Nectanebo II. |
| `[met-saiah]` | The Metropolitan Museum of Art, [stela of Saiah, 22.3.31](https://www.metmuseum.org/art/collection/search/550806), both faces, late Dynasty 22–23. |
| `[met-tapenu]` | The Metropolitan Museum of Art, [arc sistrum of Tapenu, 68.44](https://www.metmuseum.org/art/collection/search/553814), ca. 1200–600 BCE. |
| `[quack-2015]` | Joachim Friedrich Quack, [Importing and Exporting Gods?](https://archiv.ub.uni-heidelberg.de/propylaeumdok/4349/1/Quack_Importing_and_exporting_gods_2015.pdf#page=9) (2015), 263–264, notes 41–42. |
| `[quack-2019]` | Joachim Friedrich Quack, [The Planets in Ancient Egypt](https://doi.org/10.1093/acrefore/9780190647926.013.61) (2019), discussion of Mercury and the Ramesside twilight formula. |
| `[singer-2023]` | Graciela Singer, [Beyond Amarna](https://doi.org/10.21814/diacritica.4757), *Diacrítica* 37.2 (2023), 56–57, including EA 21 and EA 23 in William Moran’s translation. |
| `[tarasenko-2025]` | Mykola Tarasenko, [Visuality of the Invisible](https://www.mdpi.com/2076-0752/14/4/87), *Arts* 14.4 (2025), fig. 5 and discussion of the two Greenfield scenes. |
| `[tell-edfu]` | Yale Egyptology, Tell Edfu Project, [Overview of other Edfu monuments](https://egyptology.yale.edu/expeditions/current-expeditions/tell-edfu-project/overview-other-edfu-monuments), cemetery and “Meet Isi, the Governor of Edfu.” |
| `[tobin-2010]` | V. A. Tobin, [Gender Symbolism in the Pyramid Texts](https://ssea2020.thessea.org/images/SSEA_assets/journals/JSSEA_37.pdf#page=106), *JSSEA* 37 (2010), p. 106, on PT 211 and the personified West. |
| `[tla-astarte]` | Lutz Popko, [pBN 202 + pAmherst 9](https://thesaurus-linguae-aegyptiae.de/object/7SAABXFCZZDKLC4JV5NYV623YI), *Thesaurus Linguae Aegyptiae*, object record and dating discussion. |
| `[turin-neferabu]` | Museo Egizio, Turin, [stela of Neferabu, Cat. 1593](https://collezioni.museoegizio.it/en-GB/material/Cat_1593), Dynasty 19. The catalogue gives excerpts from the inscription. |
| `[ucl-bd151]` | UCL, Digital Egypt for Universities, [Book of the Dead, Chapter 151](https://www.ucl.ac.uk/museums-static/digitalegypt/literature/religious/hpres151.html), New Kingdom comparison after Barbara Lüscher. |
| `[ucl-canopic]` | UCL, Digital Egypt for Universities, [Canopic jars](https://www.ucl.ac.uk/museums-static/digitalegypt/burialcustoms/canopic.html), typology and contents. |
| `[ucl-elkab]` | UCL, Digital Egypt for Universities, [Elkab](https://www.ucl.ac.uk/museums-static/digitalegypt/elkab/index.html). |
| `[ucl-flood]` | UCL, Digital Egypt for Universities, [The Hymn to the Nile flood](https://www.ucl.ac.uk/museums-static/digitalegypt/literature/floodindex.html) and [translation](https://www.ucl.ac.uk/museums-static/digitalegypt/literature/floodtransl.html), with transliteration and section numbers after Helck (1972). |
| `[ucl-hepres]` | UCL, Digital Egypt for Universities, [Book of the Dead of Hepres, UC 71000](https://www.ucl.ac.uk/museums-static/digitalegypt/literature/religious/hprs1.html), [112](https://www.ucl.ac.uk/museums-static/digitalegypt/literature/religious/hprs112.html), [113](https://www.ucl.ac.uk/museums-static/digitalegypt/literature/religious/bd113.html), [114](https://www.ucl.ac.uk/museums-static/digitalegypt/literature/religious/bd114.html). |
| `[ungureanu-2022]` | Viorela Atena Ungureanu, [*Recurrences in iconographic programmes of Late Period Egyptian monuments for the afterlife*](https://discovery.ucl.ac.uk/id/eprint/10166710/4/Ungureanu_10166710_thesis_Vol.%201.pdf#page=150), UCL doctoral thesis (2022), I, 149–150. |

## Cited at second hand — public domain, not archived

Works Budge or Breasted cite that this reference has not yet fetched. An entry
may carry the key so the chain of attribution is visible; the claim rests on
the archived author's report of the work, and the entry says so.

| Key | Work |
|---|---|
| `[brugsch-religion]` | Brugsch, *Religion und Mythologie der alten Aegypter* (1885–88) |
| `[maspero-myth]` | Maspero, *Études de mythologie et d'archéologie égyptiennes* / *La mythologie égyptienne* (1889–93) |
| `[muller-asien]` | W. Max Müller, *Asien und Europa nach altägyptischen Denkmälern* (1893) |
| `[wiedemann]` | Wiedemann, *The Religion of the Ancient Egyptians* (1897) |
| `[meyer]` | Eduard Meyer, as cited by Breasted on Khenti-Amentiu; the exact work is not identifiable from Breasted's abbreviated citation |
| `[diodorus]` | Diodorus Siculus, *Bibliotheca historica* I — as relayed by Budge |
| `[horapollo]` | Horapollo, *Hieroglyphica* — late antique, unreliable on hieroglyphs; used only for what it reports, never for readings |
| `[classical]` | classical authors (Strabo, Aelian, Pliny) quoted collectively by Budge on Apis; used where Budge does not name which one |

## Primary texts with no public-domain edition identified yet

These keys are **placeholders**. They mark that a claim rests on a named text
whose public-domain edition this reference has not located. Do not treat any of
them as resolved until a row above carries the edition.

| Key | Text |
|---|---|
| `[shabaka-stone]` | the Shabaka Stone (British Museum EA 498) — the Memphite theology |
| `[book-heavenly-cow]` | the Book of the Heavenly Cow |
| `[bremner-rhind]` | Papyrus Bremner-Rhind (British Museum EA 10188) — Faulkner's edition is in copyright |
| `[esna-inscriptions]` | the Esna temple inscriptions |
| `[birch-select-papyri]` | Birch, *Select Papyri in the Hieratic Character* (1841–60) — the hieratic text of the Nile hymn |
| `[kagemni-i]` | the Instruction addressed to Kagemni (Papyrus Prisse) |

## Tier C — aggregate lists (census only)

`[wp-<slug>]` — English Wikipedia. Sufficient to establish that a name is *in
circulation*; never sufficient to establish that it is *attested*.

The one live key of this shape is `[wp-list-egyptian-deities]` — the *List of
Egyptian deities* article the census was extracted from (retrieved 2026-07-28).
Every stub and audit entry cites it, and nothing else does.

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
