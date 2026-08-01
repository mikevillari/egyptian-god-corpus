#!/usr/bin/env python3
"""Source historical plates from Wikimedia Commons, with provenance.

This fills the *other* half of the two-track rule. New art is generated for this
reference and captioned as such; plates are genuine period images, and they are
worth having only if we can say exactly what each one is.

**Licence is a hard gate.** Nothing downloads unless Commons reports a
public-domain licence. A plate whose rights are unclear is worse than no plate:
this reference exists to be checkable.

    python3 scripts/fetch-plates.py --search "Papyrus of Ani"    # explore
    python3 scripts/fetch-plates.py --fetch                      # pull the curated list
"""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "site" / "static" / "img"
OUT = ROOT / "data" / "plates.json"
API = "https://commons.wikimedia.org/w/api.php"
UA = "EgyptianGodCorpus/1.0 (mikevillari@gmail.com)"

# Commons returned HTTP 429 when this ran unthrottled (C331). One second between
# every network call — both the API queries and the image downloads. Defined here
# because the first attempt at this fix added the sleep() and neither the import
# nor the constant, so it had never once run (C387).
THROTTLE = 1.0

# Licence strings we accept. Anything else is refused, loudly.
PD_OK = re.compile(r"\bPD\b|public\s*domain|CC0", re.I)
PD_BAD = re.compile(r"fair\s*use|non-?commercial|by-nc|no\s*known", re.I)


def api(**params):
    params.setdefault("format", "json")
    params.setdefault("action", "query")
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    time.sleep(THROTTLE)
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode())


def search(term, limit=12):
    res = api(list="search", srsearch=term, srnamespace=6, srlimit=limit)
    return [r["title"] for r in res["query"]["search"]]


# 900px is generous for a 15rem gallery tile and a 14rem entry slot, and keeps
# the gallery page from running to double-digit megabytes. Commons resizes
# server-side, so we never download the full-resolution original.
def info(title, width=900):
    res = api(titles=title, prop="imageinfo",
              iiprop="url|extmetadata|size", iiurlwidth=width)
    pages = res["query"]["pages"]
    page = next(iter(pages.values()))
    ii = page.get("imageinfo")
    if not ii:
        return None
    d = ii[0]
    ext = d.get("extmetadata", {})

    def field(k):
        v = ext.get(k, {}).get("value", "")
        return re.sub(r"<[^>]+>", "", v).strip()

    return {
        "title": page["title"],
        "thumb": d.get("thumburl") or d.get("url"),
        "descriptionurl": d.get("descriptionurl"),
        "licence": field("LicenseShortName") or field("License"),
        "artist": field("Artist"),
        "date": field("DateTimeOriginal") or field("DateTime"),
        "credit": field("Credit"),
        "description": field("ImageDescription")[:400],
    }


def tidy(value, limit=90):
    """Commons metadata is machine-shaped: Wikidata date serialisations, leaked
    filenames, HTML entities, dangling field labels. None of that belongs in
    display prose (06-EDITORIAL-STANDARD.md rule 2), so clean it on the way in."""
    if not value:
        return ""
    v = html.unescape(value)
    v = re.sub(r"\s*date\s*QS:\S*", "", v, flags=re.I)      # QS:P571,+1070-00-00T…
    v = re.sub(r"\s*QS:\S*", "", v)
    v = re.split(r"\s*\b(?:Period|Dynasty|Reign|Accession\s+Number)\s*:", v)[0]
    v = re.sub(r"^\S+\.(?:jpg|jpeg|png|tif|tiff|svg)\s*:\s*", "", v, flags=re.I)
    v = re.sub(r"\s+", " ", v).strip(" .,;:—-")
    if len(v) > limit:
        v = v[:limit].rsplit(" ", 1)[0].rstrip(" .,;:") + "…"
    return v


# A Commons "date" is often the upload timestamp, not the artwork's date. On a
# page about provenance, printing 2013-01-11 beside an ancient serpent implies
# the serpent is from 2013. If we cannot tell what the date refers to, say
# nothing.
UPLOAD_STAMP = re.compile(
    r"^\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2}(?::\d{2})?)?$"
    r"|^\d{1,2} \w+ \d{4},? \d{2}:\d{2}"
)

# Commons often runs the date straight into a period descriptor:
# "between 722 and 332 BC Late Period Dynasty 30". Once an era marker appears,
# the date has ended — everything after it is catalogue apparatus.
ERA_END = re.compile(r"^(.*?\b(?:BCE|BC|CE|AD|B\.C\.?|A\.D\.?))\b")

# Credits that carry no information: a bare filename, or Commons boilerplate.
JUNK_CREDIT = re.compile(
    r"^\S+\.(?:jpg|jpeg|png|tif|tiff|svg)$"
    r"|^This is a (?:photographic|faithful)"
    r"|^This file was donated"
    r"|^own work\b",
    re.I,
)


def useful_date(value):
    v = tidy(value, 60)
    if UPLOAD_STAMP.match(v):
        return ""
    era = ERA_END.match(v)
    return era.group(1).strip() if era else v


def useful_credit(value):
    v = tidy(value, 90)
    return "" if (not v or JUNK_CREDIT.match(v)) else v


def is_public_domain(meta):
    lic = meta.get("licence", "")
    if not lic or PD_BAD.search(lic):
        return False
    return bool(PD_OK.search(lic))


# ---------------------------------------------------------------- curated list
#
# slug -> (Commons file title, the caption this reference will publish)
# Each entry's own art notes named what it wanted; these are the matches found.
# The licence gate is necessary and NOT sufficient. Commons search returns plenty
# of public-domain files that are editorially wrong: a search for "Bennu" returned
# "Bennu bird Barnstar.svg" — a Wikipedia award graphic, CC0 and completely
# unusable — and searches for Sobek and Neith returned modern SVG redrawings, which
# are public domain but are not historical plates. Nothing goes in this dict without
# a human reading the title and deciding it is a genuine period image. See C324 and
# the reject list in 03-RESEARCH-QUEUE.md.
CURATED = {
    # --- batch 72 additions: five more, all Walters/BM catalogued ---
    # --- batch 104: the judgment vignette, claimed by the Hall Door page. Three pages want
    # this scene (hall door, assessors, maat); the page that can actually carry a plate takes
    # it. Possible now that the gallery routes page slugs (C410).
    "the-door-of-the-hall-of-two-truths": (
        "File:BD Weighing of the Heart.jpg",
        "The weighing of the heart — the hall the door at its end refuses to open"),

    # --- batch 103: the page image for /harper/. A tomb-owner seated before a harpist is
    # the exact scene the Song of the Harper was performed in — and the poem is cut on a
    # tomb wall "in front of the Harper" (C404). The slug is the PAGE, not a god; plates.json
    # keys on slug and the harper page claims this one.
    "the-song-of-the-harper": (
        "File:Egyptian - Ankh-ef-en-Sekhmet Entertained by a Harpist - Walters 2238.jpg",
        "Ankh-ef-en-Sekhmet seated before a harpist — the setting the Song of the Harper was sung in"),

    "taweret":  ("File:Egyptian - Taweret - Walters 481539.jpg",
                 "Taweret — hippopotamus body, lion's legs, upright and pregnant"),
    "imhotep":  ("File:Egyptian - Seated Imhotep - Walters 54402.jpg",
                 "Imhotep seated with an open papyrus across his knees"),
    "nehebkau": ("File:Egyptian - Neheb-kau - Walters 481615 - Right.jpg",
                 "Neheb-kau, the serpent who binds the kas"),
    "apis":     ("File:Egyptian - Statuette of the Apis Bull - Walters 542127.jpg",
                 "The Apis bull, with the sun-disk between his horns"),
    # A gaming board, not a cult image — but the game is named for the coiled
    # serpent and the caption says exactly that, per C329.
    "mehen":    ("File:British Museum Mehen Board.jpg",
                 "A mehen board — the game named for the serpent who coils round the sun"),

    # --- batch 71 additions: museum-collection phrasing, five more ---
    "khnum":    ("File:Egyptian - Khnum - Walters 22342 - Three Quarter.jpg",
                 "Khnum, ram-headed — the potter who shapes bodies on his wheel"),
    "khonsu":   ("File:Egyptian - Statue of a Standing Khonsu - Walters 54395 - Three Quarter.jpg",
                 "Khonsu standing, in the sidelock and close-fitting wrap of a divine child"),
    "neith":    ("File:Seated Statuette of the Goddess Neith LACMA 50.14.1.jpg",
                 "Neith seated — a statuette from the Late Period"),
    "khepri":   ("File:Ancient Egyptian Scarabs.jpg",
                 "Scarabs — the commonest surviving Egyptian object, and the beetle of becoming"),
    # Titled only as a falcon-headed crocodile; that composite IS Sobek-Ra, and the
    # caption says so rather than claiming a plain Sobek.
    # RE-CURATED batch 92 (C389). The Walters "Crocodile with the Head of a Falcon"
    # title 404s on Commons — the file was renamed or removed after it was curated, and
    # a fetch list is only as stable as the filenames in it. Replacement is a genuine
    # Late Period object; note the caption says what it IS (a man presenting a shrine)
    # rather than pretending it is a cult image of the god. Every PD alternative showing
    # Sobek directly is a modern Kom Ombo photograph under CC BY-SA, correctly refused
    # by the licence gate.
    "sobek":    ("File:Statue presenting a shrine with an image of the god Sobek, graywacke - Museo Egizio Turin C 3043 p01.jpg",
                 "A greywacke figure presenting a shrine that holds an image of Sobek — Turin, Late Period"),

    # --- batch 70 additions: five ● full entries that had no plate ---
    "bes":      ("File:Necklace with the head of the Egyptian god Bes MET DT259792.jpg",
                 "A necklace carrying the head of Bes — the god worn, not enthroned"),
    "geb":      ("File:Egyptian god Geb and goddess Nut, from the Greenfield papyrus.jpg",
                 "Geb below and Nut arched above, from the Greenfield Papyrus"),
    "nut":      ("File:The Sacred Books and Early Literature of the East, vol. 2, pg. 304-305, Nut.jpg",
                 "Nut arched over the earth, from a 1917 reproduction"),
    "nekhbet":  ("File:Vautour (Nekhbet) - Musée du Louvre Antiquités égyptiennes N 3643.jpg",
                 "The vulture of Nekhbet, wings spread — the sheltering posture"),
    "wadjet":   ("File:Egyptian - Standing Wadjet - Walters 571421 - Right.jpg",
                 "Wadjet standing, cobra-headed"),

    "osiris":   ("File:BD Ani before Osiris.jpg",
                 "The scribe Ani presented before Osiris enthroned"),
    "maat":     ("File:BD Weighing of the Heart.jpg",
                 "The heart weighed against the feather of Maat"),
    "anubis":   ("File:BD Ani and Tutu.jpg",
                 "Ani and his wife Tutu before the gods"),
    "ammit":    ("File:Ammit BD.jpg",
                 "Ammit crouched beside the balance, waiting"),
    "apophis":  ("File:Apep 1.jpg",
                 "Apep, the serpent that attacks the sun barque"),
    "sekhmet":  ("File:Statue of the goddess Sekhmet, granodiorite - Museo Egizio Turin C 250 p02.jpg",
                 "Granodiorite statue of Sekhmet, one of the hundreds commissioned by Amenhotep III"),
    "ptah":     ("File:Ptah Statue MET DP216330.jpg",
                 "Ptah, mummiform, in his close-fitting cap"),
    "hathor":   ("File:Column with Hathor-emblem capital and names of Nectanebo I on the shaft MET DP321621.jpg",
                 "A Hathoric column capital — her face carved on all four sides"),
    "isis":     ("File:Painted & coated wood statue of goddess Isis, Ptolemaic Period, 332-30 BC (28376587236).jpg",
                 "Painted wooden statue of Isis, Ptolemaic period"),
    "nephthys": ("File:Amulet depicting the goddess Nephthys, faience - Museo Egizio, Turin C 373 p01.jpg",
                 "Faience amulet of Nephthys, crowned with the signs that spell her name"),
    "thoth":    ("File:Two-sided stela of pluriform Thoth (1st-2nd centuries AD) MET 55.143.jpg",
                 "Stela of Thoth in several forms, Roman period"),
    "set":      ("File:Set animal.svg",
                 "The Set animal — curved snout, squared ears, forked upright tail"),
    "amun":     ("File:Theban region, Temple Complex of Amon in Karnak, Temple of Amun, photo 12 of 46 - Archivio fotografico Museo Egizio, Turin C01129.jpg",
                 "The temple complex of Amun at Karnak, photographed for the Museo Egizio"),
    "ra":       ("File:Theban region, Deir el-Medina, TT1, tomb of Sennedjem, 1905-1914, photo 7 of 9 - Archivio fotografico Museo Egizio, Turin C00077.jpg",
                 "Painted tomb chamber of Sennedjem at Deir el-Medina"),
}


def fetch_one(slug, title, caption, records):
    meta = info(title)
    if not meta:
        print(f"  ✗ {slug}: not found — {title}")
        return
    if not is_public_domain(meta):
        print(f"  ✗ {slug}: REFUSED, licence not public domain "
              f"({meta['licence'] or 'none reported'})")
        return

    ext = ".png" if meta["thumb"].lower().endswith(".png") else ".jpg"

    def grab(url, path):
        time.sleep(THROTTLE)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            path.write_bytes(r.read())

    # Two sizes. The gallery grid shows tiles ~240px wide; serving the 900px
    # file there would put ~26 MB on one page once every entry has a plate.
    # Commons resizes server-side, so the small one costs nothing to ask for.
    dest = IMG / f"plate-{slug}{ext}"
    grab(meta["thumb"], dest)

    thumb_dest = IMG / f"plate-{slug}-thumb{ext}"
    small = info(title, width=420)
    grab((small or meta)["thumb"], thumb_dest)

    records.append({
        "slug": slug,
        "file": dest.name,
        "thumb": thumb_dest.name,
        "caption": caption,
        "commons_title": meta["title"],
        "commons_page": meta["descriptionurl"],
        "licence": meta["licence"],
        "artist": tidy(meta["artist"], 70),
        "date": useful_date(meta["date"]),
        "credit": useful_credit(meta["credit"]),
    })
    print(f"  ✓ {slug}: {meta['licence']} — {dest.name} + thumb")


def main():
    if "--search" in sys.argv:
        term = sys.argv[sys.argv.index("--search") + 1]
        for t in search(term):
            m = info(t)
            if not m:
                continue
            ok = "PD " if is_public_domain(m) else "NO "
            print(f"{ok} {t}\n     licence: {m['licence']} | date: {m['date'][:60]}")
        return

    IMG.mkdir(parents=True, exist_ok=True)
    records = []
    print(f"fetching {len(CURATED)} plates (public domain only)…")
    for slug, (title, caption) in CURATED.items():
        fetch_one(slug, title, caption, records)

    payload = {
        "about": "Historical plates — genuine period images, the other half of the two-track rule.",
        "rule": ("Every plate is public domain and carries its source. New art is generated "
                 "for this reference and is captioned separately; the two are never mixed."),
        "source": "Wikimedia Commons",
        "licence_gate": "Only files Commons reports as public domain are accepted.",
        "count": len(records),
        "plates": records,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2))
    print(f"\n{len(records)} plates -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
