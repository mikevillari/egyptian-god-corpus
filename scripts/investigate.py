#!/usr/bin/env python3
"""Build the 'Investigated claims' body for a figure with no high-tier source.

Imported by generate-entries.py. Everything produced here is **inference**, and
the section it feeds carries a standing notice saying so (see ENTRY-FORMAT.md
§3b). The aim is to give a researcher somewhere to start, not to assert facts.

Three kinds of lead are generated, all rule-based and all reproducible:

1. **Onomastic gloss** — Egyptian divine names are highly compositional, and
   Budge-era transliterations reuse a small set of elements. Splitting a name
   into recognised elements suggests what it may mean and what class of being
   it may belong to.
2. **Corpus routing** — the aggregate description usually indicates which body
   of text the name would be attested in, if it is attested at all.
3. **Cross-corpus match** — the name is checked against the OCR-derived Amduat
   extraction. A hit is a real, checkable lead; it is not an attestation, since
   that extraction is itself unverified.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Recurring elements in Budge-era transliterations of divine names. Glosses are
# conventional and approximate; they are leads for verification, not readings.
ELEMENTS = {
    "neb": "lord, master",
    "nebt": "lady, mistress",
    "ami": "he/she who is in, dweller in",
    "amit": "she who is in",
    "khenti": "foremost of, chief of",
    "ur": "great",
    "urit": "great (feminine)",
    "aa": "great",
    "maa": "to see; or true, righteous",
    "ba": "the ba, the soul",
    "ka": "the ka, the double",
    "heru": "Horus",
    "neter": "god",
    "netrit": "goddess",
    "neterit": "goddess",
    "sekhem": "power, might",
    "hetep": "peace, satisfaction; an offering",
    "ankh": "life",
    "ra": "Ra, the sun",
    "tuat": "the Tuat, the underworld",
    "duat": "the Duat, the underworld",
    "aakhu": "the akh, the shining spirit",
    "khu": "the akh, the shining spirit",
    "pet": "sky, heaven",
    "ta": "land, earth",
    "mut": "mother",
    "nefer": "beautiful, good",
    "hekau": "magic, spells",
    "ari": "to make, to do",
    "up": "to open",
    "utchat": "the wedjat, the eye of Horus",
    "qerti": "the caverns (of the Nile source)",
    "her": "face; or upon",
    "hra": "face",
    "metu": "words, speech",
    "ren": "name",
    "pehti": "strength",
    "shema": "Upper Egypt",
    "meh": "Lower Egypt, the north",
    "sa": "protection; or son",
    "per": "house",
    "hunit": "youth, maiden",
    "seshem": "to lead, guide",
    "kheper": "to come into being; the scarab",
    "kheperu": "forms, transformations",
    "set": "seat, place",
    "khert": "the necropolis, that which is below",
}

# description keyword -> (what it suggests, where to look)
ROUTES = [
    (r"\bduat\b|\bunderworld\b|\btuat\b",
     "an underworld being",
     "the Amduat and the Book of Gates name lists [budge-1905], "
     "`data/amduat-hours.json`"),
    (r"assessor",
     "one of the forty-two assessors of the hall of the Two Truths",
     "BD 125 [budge-1901] and `pages/the-assessors-of-maat.md`"),
    (r"son of horus",
     "one of the four canopic guardians",
     "canopic-jar inscriptions and the Book of the Dead"),
    (r"\bnome\b|\boasis\b|\bcity\b|\bworshipp?ed at\b",
     "a local or nome deity",
     "temple inscriptions for the named site, and the nome lists"),
    (r"\bcrocodile\b|\bfalcon\b|\bram\b|\bbull\b|\bcat\b|\bcow\b|\bape\b|"
     r"\bibis\b|\bhippopotamus\b|\bserpent\b|\bsnake\b|\blion\b|\bjackal\b",
     "a deity in animal or animal-headed form",
     "iconographic surveys and the relevant temple reliefs"),
    (r"\bgoddess of\b|\bgod of\b.*\b(war|love|music|writing|harvest|grain)\b",
     "a deity with a defined domain, which usually implies a cult site",
     "temple lists and offering formulae"),
    (r"personification",
     "a personified abstraction, a large and productive class in Egyptian religion",
     "the Coffin Texts and Book of the Dead spell lists"),
    (r"\bhour\b",
     "an hour-deity of the day or night barque",
     "the Litany of Re [naville-1875] and the Amduat [budge-1905]"),
]

_amduat_cache = None


def amduat_leads():
    global _amduat_cache
    if _amduat_cache is None:
        path = ROOT / "data" / "amduat-hours.json"
        index = {}
        if path.exists():
            data = json.loads(path.read_text())
            for div in data["divisions"]:
                for d in div["named_deities"]:
                    index.setdefault(d["name"].casefold(), []).append(div["hour"])
        _amduat_cache = index
    return _amduat_cache


def gloss_name(name: str):
    """Split a name on hyphens and report recognised elements."""
    parts = [p for p in re.split(r"[-\s]+", name.lower()) if p]
    found = []
    for p in parts:
        key = p.strip(".,'")
        if key in ELEMENTS:
            found.append((key, ELEMENTS[key]))
    return found


def route(description: str):
    hits = []
    for pattern, reading, where in ROUTES:
        if re.search(pattern, description, re.I):
            hits.append((reading, where))
    return hits


def build_section(name: str, description: str) -> str:
    """Return the body of the Investigated claims section, or '' if nothing useful."""
    lines = []

    elements = gloss_name(name)
    if elements:
        listed = "; ".join(f"***{e}*** — {g}" for e, g in elements)
        lines.append(
            f"**Name elements.** Egyptian divine names are strongly "
            f"compositional, and this one appears to contain recognised "
            f"elements: {listed}. On that reading the name would describe a "
            f"function or a location rather than serve as a personal name — "
            f"which is common, and which raises the possibility that this is an "
            f"**epithet of a known deity rather than an independent god** (see "
            f"`05-TRANSLITERATION.md`, the epithet trap). The glosses above are "
            f"conventional approximations of Budge-era transliterations and have "
            f"not been checked against a grammar."
        )

    for reading, where in route(description):
        lines.append(
            f"**Classification lead.** The description supplied by the aggregate "
            f"list would make this {reading}. If that is right, the place to look "
            f"is {where}."
        )

    hits = amduat_leads().get(name.casefold())
    if hits:
        hours = ", ".join(str(h) for h in sorted(set(hits)))
        lines.append(
            f"**Possible cross-corpus match.** A name matching this one appears "
            f"in the OCR extraction of Budge's *Book of Am-Tuat* at hour(s) "
            f"{hours} (`data/amduat-hours.json`). That extraction is itself "
            f"unverified — the scan garbles diacritics — so this is a lead to "
            f"check against the page images, **not** an attestation. If it holds, "
            f"this entry gains a dated primary source and should be rewritten."
        )

    if not lines:
        return ""

    lines.append(
        "*What would settle any of the above:* the Amduat and Book of Gates "
        "rosters [budge-1905], the Book of the Dead spell list [budge-1901], and "
        "— decisively — a search of Leitz's *Lexikon der ägyptischen Götter und "
        "Götterbezeichnungen* [lgg], which indexes divine names and epithets on a "
        "scale nothing else approaches."
    )
    return "\n\n".join(lines)
