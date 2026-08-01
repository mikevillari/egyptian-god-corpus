#!/usr/bin/env python3
"""Extract the seven Arits and their twenty-one guardians from Book of the Dead
chapter CXLVII, as printed in Budge's Papyrus of Ani (1895).

Each Arit is a gateway with three named officers: a **doorkeeper**, a **watcher**
and a **herald**. Budge gives the names and, in footnotes, translations for many of
them.

Deterministic: parses the archived OCR, no hand-entered names. Writes
data/arits.json. Re-run after any change to the source file.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources-texts" / "budge-1895-book-of-the-dead-ani-ocr.txt"
OUT = ROOT / "data" / "arits.json"

ORDINALS = ["First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh"]
PYLON_ORDINALS = ORDINALS + ["Eighth", "Ninth", "Tenth"]

# Chapter CXLVI: ten pylons (Sebkhets), each with a single named doorkeeper.
# 21 arit guardians + 10 pylon doorkeepers = 31, which is exactly the count the
# aggregate census gives for this group.
# Each pylon is introduced by a description not of its guardian but of THE GATE,
# which is female: "Lo, the lady of terrors, with lofty walls..." That description is
# better material than the doorkeeper's name and is captured here.
# Some of these sentences end in "!" rather than ".", which cost three gates on the
# first pass.
GATE_DESC = re.compile(r"\bLo,\s*(.+?)\s*[.!?]\s*The\s+name\s+of\s+the\s+doorkeeper", re.I | re.S)
# The vignette gives the guardian's form: "guarded by a lion-headed deity", "guarded
# by the hippopotamus deity, with her fore-feet resting upon the buckle".
GATE_FORM = re.compile(r"guarded\s+by\s+(?:a|an|the)\s+([^,;.]{3,80}?)\s*(?:deity|god)", re.I)

PYLON_KEEPER = re.compile(
    r"name\s+of\s+the\s+doorkeeper\s+is\s+([A-Z][A-Za-z^\-\'\s]{1,40}?)"
    r"(?=\s*(?:[;.,(]|\d|Vignette|Text|$))",
    re.I,
)

# "The name of the doorkeeper is X ; the name of the (2) watcher is Y ; the name
# of the herald is Z." OCR sprinkles bracketed line numbers and footnote digits
# through it, so the numbers are stripped before matching.
# Stop the name capture at a semicolon, a full stop, or the start of the next
# clause. Without the stop-words the seventh Arit — which lacks a semicolon before
# "and the name of the herald" — swallowed two names into one field, and the
# fourth ran on into the following speech.
ROLE = re.compile(
    r"the\s+name\s+of\s+(?:the\s+)?(doorkeeper|watcher|herald)\s+is\s+"
    r"([A-Z][A-Za-z^\-\'\s]{1,40}?)"
    r"(?=\s*(?:[;.,(]|\d|and\s+the\s+name|Saith|Words|$))",
    re.I,
)

# OCR damage that survives cleaning, kept visible rather than silently corrected.
# A caret is the scan's rendering of a letter it could not resolve.
def ocr_suspect(name: str) -> bool:
    return "^" in name or "(?)" in name or name.endswith("-")


# Vignette descriptions: "guarded by three gods ; the first of whom has the head of
# a lion, the second the head of a man, and the third the head of a dog". The heads
# are the only iconography these guardians have, so they are worth capturing.
HEADS = re.compile(r"the\s+head\s+of\s+an?\s+([a-z]+)", re.I)
# "The first holds an ear of corn (?), and each of the others a knife."
HOLDS = re.compile(r"(?:hold[s]?|holding)\s+(?:an?\s+)?(ear\s+of\s+corn|knife|knives)", re.I)


def tidy_gate(text: str) -> str:
    """Drop footnote debris from a gate description.

    Budge's footnotes are interleaved with the running text and the OCR renders
    their hieroglyphs as long runs of punctuation. A description that still contains
    such a run is truncated at it rather than published with the noise in.
    """
    text = re.sub(r"\s+", " ", text).strip()
    m = re.search(r"\s\d?\s?(?:Van|Var|Reading|See)\b", text)
    if m:
        text = text[:m.start()]
    m = re.search(r"[^\w\s,;.!?()'\-’—]{2,}", text)
    if m:
        text = text[:m.start()]
    return text.strip(" ,;.")


def clean(name: str) -> str:
    name = re.sub(r"\s+", " ", name)
    name = re.sub(r"\(\d+\)", " ", name)          # OCR line markers
    name = re.sub(r"\s*[;,.]\s*$", "", name)
    name = re.sub(r"\s*\d+\s*$", "", name)         # trailing footnote digit
    name = name.replace(" - ", "-").replace("- ", "-")
    return name.strip(" .,;")


def main() -> int:
    if not SRC.exists():
        print(f"missing source: {SRC.relative_to(ROOT)}")
        return 1
    text = re.sub(r"\s+", " ", SRC.read_text(errors="ignore"))
    text = re.sub(r"\(\d+\)", " ", text)                # OCR line markers

    # The scan sprinkles quotation marks and footnote digits through the running
    # text, and they land inside the very phrases we match on — "The name of the
    # \" doorkeeper is Neruit" lost the first pylon entirely, and the ninth
    # doorkeeper came out as "Ari-" because his name is broken by a footnote
    # marker and a quote. Names never contain quotes, so strip them first.
    text = text.replace("\u201c", " ").replace("\u201d", " ").replace('"', " ")
    text = re.sub(r"\b44\b", " ", text)                  # OCR renders a quote as 44
    text = re.sub(r"(?<=[A-Za-z]-)\s*\d+\s*'?\s*(?=[a-z])", "", text)  # Ari- 4 'su -> Ari-su
    text = re.sub(r"\s+", " ", text)

    arits = []
    for i, ordinal in enumerate(ORDINALS, start=1):
        m = re.search(rf"The\s+{ordinal}\s+Arit\b", text)
        if not m:
            continue
        # window runs to the next Arit heading, or 2500 chars
        nxt = None
        if i < len(ORDINALS):
            nxt = re.search(rf"The\s+{ORDINALS[i]}\s+Arit\b", text[m.end():])
        window = text[m.end(): m.end() + (nxt.start() if nxt else 2500)]

        # The vignette sits just BEFORE the "The Nth Arit" text heading.
        pre = text[max(0, m.start() - 700): m.start()]
        heads = [h.lower() for h in HEADS.findall(pre)][-3:]
        # The sixth vignette reads "the first with the head of a jackal, and the
        # second and third the head of a dog" — one head phrase covering two gods.
        if len(heads) == 2 and re.search(r"second\s+and\s+third", pre, re.I):
            heads = [heads[0], heads[1], heads[1]]
        holds = [h.lower().replace("knives", "knife") for h in HOLDS.findall(pre)]

        officers = {}
        for role, name in ROLE.findall(window):
            role = role.lower()
            if role not in officers:
                officers[role] = clean(name)
        if officers:
            row = {"arit": i, "ordinal": ordinal, **officers}
            if len(heads) == 3:
                row["heads"] = heads
            if holds:
                row["holds"] = holds
            flagged = sorted(k for k, v in officers.items() if ocr_suspect(v))
            if flagged:
                # Same convention as the assessor extraction: OCR-derived values
                # that a human must check are marked, never quietly cleaned up.
                row["requires_verification"] = flagged
            arits.append(row)

    # --- the ten pylons of chapter CXLVI ---
    pylons = []
    cxlvi = text.find("The First Pylon")
    if cxlvi > 0:
        region = text[cxlvi:]
        for i, ordinal in enumerate(PYLON_ORDINALS, start=1):
            m = re.search(rf"The\s+{ordinal}\s+Pylon\b", region, re.I)
            if not m:
                continue
            nxt = None
            if i < len(PYLON_ORDINALS):
                nxt = re.search(rf"The\s+{PYLON_ORDINALS[i]}\s+Pylon\b", region[m.end():], re.I)
            window = region[m.end(): m.end() + (nxt.start() if nxt else 2000)]
            k = PYLON_KEEPER.search(window)
            g = GATE_DESC.search(window)
            # The vignette label IS the first "The Nth Pylon" occurrence and the form
            # follows it ("The second Pylon, which is guarded by a lion-headed
            # deity"). Searching backwards picked up the PREVIOUS pylon's guardian and
            # shifted every form by one.
            f = GATE_FORM.search(window[:400])
            row = {"pylon": i, "ordinal": ordinal,
                   "doorkeeper": clean(k.group(1)) if k else None,
                   "gate": tidy_gate(g.group(1)) if g else None,
                   "guardian_form": re.sub(r"\s+", " ", f.group(1)).strip() if f else None}
            flagged = []
            if row["doorkeeper"] and ocr_suspect(row["doorkeeper"]):
                flagged.append("doorkeeper")
            # A missing or obviously truncated gate description means the footnote
            # debris ate it. Recorded as incomplete rather than left looking whole.
            if not row["gate"] or len(row["gate"]) < 40:
                flagged.append("gate")
            if not row["guardian_form"]:
                flagged.append("guardian_form")
            if flagged:
                row["requires_verification"] = flagged
            pylons.append(row)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "source": "budge-1895",
        "locus": "Book of the Dead ch. CXLVII, Papyrus of Ani",
        "note": ("Seven gateways, each with a doorkeeper, a watcher and a herald. "
                 "Names as Budge transliterates them; his footnote glosses are not "
                 "captured here and must be read from the source. Fields listed under "
                 "requires_verification carry unresolved OCR and must be checked "
                 "against the scan before use."),
        "arits": arits,
        "pylons": pylons,
    }
    new = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if OUT.exists() and OUT.read_text() == new:
        print(f"arits: unchanged ({len(arits)} arits)")
        return 0
    OUT.write_text(new)
    named = sum(1 for a in arits for k in ("doorkeeper", "watcher", "herald") if a.get(k))
    keepers = sum(1 for p in pylons if p.get("doorkeeper"))
    print(f"arits: {len(arits)} gateways / {named} guardians · "
          f"{len(pylons)} pylons / {keepers} doorkeepers · total {named + keepers} "
          f"-> {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
