#!/usr/bin/env python3
"""Static site generator for the Egyptian God corpus.

No frameworks, no dependencies — house convention. Reads only from `data/`
(never from `entries/*.md`; `scripts/build-json.py` has already parsed those)
and writes a complete static site to `site/dist/`.

    python3 site/build.py
    python3 site/serve.py        # preview

Art slots degrade: every image slot renders a CSS-drawn placeholder until the
matching file appears in `site/static/img/`. See VISUAL-ASSETS.md.
"""
from functools import lru_cache
import struct
import hashlib
import html
import json
import os
import re
import shutil
import sys
from datetime import date
from pathlib import Path

import md

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from art_eligibility import hold_reason

SITE = ROOT / "site"
DATA = ROOT / "data"
# ".nosync" keeps this out of iCloud Drive. dist/ is disposable generated
# output, and syncing ~560 files per build produced conflict copies by the
# thousand. Regenerate with build.py; never edit or sync it.
DIST = SITE / "dist.nosync"
STATIC = SITE / "static"

SITE_TITLE = "The Egyptian God Corpus"
TAGLINE = "A verifiable reference to the gods, demons, and named dead of ancient Egypt"

# ---------------------------------------------------------------- launch config
#
# NOINDEX keeps the whole site out of search results. It is True by default,
# following the Night Parade pattern of not indexing until the work is promoted.
# **Flip this to False on launch day** — nothing else gates discoverability.
# BASE_URL is only needed for absolute URLs in OpenGraph tags and the sitemap;
# set it once the domain is decided.
NOINDEX = False
BASE_URL = "https://netjeru.org"          # e.g. "https://example.org" — no trailing slash


# ---------------------------------------------------------------- grades

GRADES = {
    "full":      ("●", "full",       "Multiple attestations across periods."),
    "partial":   ("◐", "partial",    "Genuinely attested, but the record is thin or single-period."),
    "name-only": ("○", "name-only",  "The evidence supports only a name or a limited role."),
    "audit":     ("⚠", "audit",      "Attestation could not be verified. This entry is the audit."),
    "stub":      ("☐", "stub",       "Unverified. Do not cite."),
    # Pointer entries carry this grade and it was never declared here, so their
    # "Cite this entry" box rendered as "Research grade:  — " with an empty
    # pill and a dangling dash.
    "duplicate": ("⇄", "duplicate",  "A second spelling or roster listing of a "
                                     "name entered elsewhere."),
}

BADGE_ORDER = ["Early Dynastic", "Old Kingdom", "Middle Kingdom", "New Kingdom",
               "Late & Ptolemaic", "Greco-Roman", "Modern reception"]

# Rendered above every retelling unless the file overrides it. The retelling is
# synthesis and says so — that is what buys it the freedom to be readable.
SYNTHESIS_NOTE = (
    "**A retelling, not a translation.** What follows is the story as it is commonly "
    "told, drawn together from the better popular and scholarly accounts. It is not "
    "keyed to any single ancient text, and the ancient sources rarely agree with each "
    "other as neatly as a retelling has to. The attested record — with its sources, "
    "its gaps, and its disagreements — is below."
)

SECTION_ORDER = [
    "Overview", "Attestation history", "What the texts say", "What is claimed",
    "Iconography", "Cult and practice", "Local variation", "Reception",
    "Why this entry exists", "What was checked", "What was found",
    "Research status", "How much weight this carries",
]


def load(name):
    p = DATA / name
    return json.loads(p.read_text()) if p.exists() else None


# Plain-English glance lines for the site's own vocabulary. A reader meeting
# "Old Kingdom" or "name-only" for the first time should not have to look it up.
_GLOSS = load("glossary.json") or {}
BADGE_GLOSS = {b["badge"]: b for b in _GLOSS.get("badges", [])}
GRADE_GLOSS = {g["grade"]: g["short"] for g in _GLOSS.get("grades", [])}
CHIP_GLOSS = {c["chip"]: c["short"] for c in _GLOSS.get("chips", [])}
VERDICT_GLOSS = {v["verdict"]: v for v in _GLOSS.get("verdicts", [])}

# Historical plates — genuine period images with their provenance. The other
# half of the two-track rule; never mixed with the generated art.
ILLUSTRATIONS = load("illustrations.json") or {}
_PLATES = load("plates.json") or {"plates": []}
PLATE_BY_SLUG = {p["slug"]: p for p in _PLATES.get("plates", [])}

# Unicode hieroglyphic writings, checkable sign by sign against the Gardiner
# list. Shown with a caveat until each is confirmed — see data/hieroglyphs.json.
_HIERO = load("hieroglyphs.json") or {"names": []}
HIERO_BY_SLUG = {h["slug"]: h for h in _HIERO.get("names", [])}
HIERO_VERIFIED = _HIERO.get("status") == "verified"


@lru_cache(maxsize=None)
def _img_dims(path_str):
    """(w, h) read from the file header. Cached: the same art is emitted many times."""
    p = Path(path_str)
    try:
        if p.suffix == ".svg":
            head = p.read_text(errors="ignore")[:800]
            vb = re.search(r'viewBox="[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)"', head)
            w = re.search(r'width="(\d+)', head)
            h = re.search(r'height="(\d+)', head)
            if w and h:
                return int(w.group(1)), int(h.group(1))
            return (int(float(vb.group(1))), int(float(vb.group(2)))) if vb else None
        with p.open("rb") as fh:
            sig = fh.read(2)
            fh.seek(0)
            if sig == b"\x89P":                       # PNG
                fh.seek(16)
                return struct.unpack(">II", fh.read(8))
            if sig == b"\xff\xd8":                    # JPEG
                fh.seek(2)
                while True:
                    b = fh.read(1)
                    while b and b != b"\xff":
                        b = fh.read(1)
                    marker = fh.read(1)
                    while marker == b"\xff":
                        marker = fh.read(1)
                    if not marker:
                        return None
                    if marker[0] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6,
                                     0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        fh.read(3)
                        hh, ww = struct.unpack(">HH", fh.read(4))
                        return ww, hh
                    seg = fh.read(2)
                    if len(seg) < 2:
                        return None
                    fh.seek(struct.unpack(">H", seg)[0] - 2, 1)
    except Exception:
        return None
    return None


# Static assets are served with `cache-control: max-age=31536000` — one year — and were
# referenced by bare filename. So any CSS or JS fix was invisible to every returning
# visitor until 2027: the file changed on the server and no browser ever re-requested it.
# That is how six shipped fixes could be live and unseen at the same time.
#
# Appending a hash of the file's own contents gives each version its own URL, so a change
# busts the cache automatically and an unchanged file stays cached. Content-based, not
# time-based, so rebuilding without editing does not needlessly re-download.
@lru_cache(maxsize=None)
def assetv(path):
    """/static/... with a ?v= content hash appended."""
    f = SITE / path.lstrip("/")
    if not f.exists():
        return path
    h = hashlib.sha1(f.read_bytes()).hexdigest()[:10]
    return f"{path}?v={h}"


# The mark is stroke="currentColor" so CSS can tint it — but it was emitted as
# <img src="mark-feather.svg">, and an SVG loaded through <img> resolves currentColor
# against its OWN document, which sets no colour, so it painted black and disappeared
# into the dark masthead. Setting `color` on the <img> cannot reach inside it; that fix
# was a no-op. Inlining the markup puts the SVG in the page's cascade, where
# currentColor means what it says (C483).
@lru_cache(maxsize=None)
def inline_svg(name, cls=""):
    f = STATIC / "img" / name
    if not f.exists():
        return ""
    svg = f.read_text().strip()
    svg = re.sub(r"^<\?xml[^>]*\?>\s*", "", svg)
    svg = svg.replace("<svg", f'<svg class="{cls}" aria-hidden="true" focusable="false"', 1)
    return svg


def asset(name, alt, cls="", kind="band", eager=False):
    """An image slot that falls back to a CSS-drawn placeholder."""
    if (STATIC / "img" / name).exists():
        # Intrinsic width/height let the browser reserve the right box before the image
        # arrives. Without them every image on the page reflows the text below it as it
        # loads — that is Cumulative Layout Shift, it is a Core Web Vitals metric, and on
        # an entry page carrying both an art portrait and a historical plate it is the
        # single largest measurable defect. Read from the file header, so the numbers
        # cannot drift from the actual assets.
        dims = _img_dims(str(STATIC / "img" / name))
        size = f' width="{dims[0]}" height="{dims[1]}"' if dims else ""
        # The hero is the largest image on the site and sits above the fold, so it is
        # the Largest Contentful Paint element. loading="lazy" on an LCP image is
        # actively harmful: the browser defers the fetch until layout, so the one
        # image the visitor is waiting for is the last one requested, and it visibly
        # pops in. Eager + high fetchpriority puts it back at the front of the queue.
        load = ('loading="eager" fetchpriority="high"' if eager
                else 'loading="lazy" fetchpriority="low"')
        return (f'<img class="asset {cls}" src="/static/img/{name}" alt="{html.escape(alt)}"'
                f'{size} {load} decoding="async">')
    return (f'<div class="asset asset--placeholder ph-{kind} {cls}" role="img" '
            f'aria-label="{html.escape(alt)}"><span>{html.escape(name)}</span></div>')


def grade_pill(grade, big=False):
    if grade not in GRADES:
        return ""
    sym, label, why = GRADES[grade]
    cls = "grade grade--" + grade + (" grade--big" if big else "")
    tip = GRADE_GLOSS.get(grade, why)
    return (f'<span class="{cls}" title="{html.escape(tip)}">'
            f'<span class="grade__sym">{sym}</span>'
            f'<span class="grade__label">{label}</span></span>')


def badge_pill(badge, dates=True):
    """The stratum badge, carrying its date range inline and its plain-English
    reading as a tooltip. The badge says *when this god first turns up in the
    written record* — not how important it was."""
    if not badge:
        return ""
    slug = re.sub(r"[^a-z0-9]+", "-", badge.lower()).strip("-")
    g = BADGE_GLOSS.get(badge)
    tip = f' title="{html.escape(g["glance"])}"' if g else ""
    suffix = (f'<span class="badge__dates">{html.escape(g["dates"])}</span>'
              if g and dates else "")
    return f'<span class="badge badge--{slug}"{tip}>{html.escape(badge)}{suffix}</span>'


def chip_pills(chips):
    out = []
    for c in chips or []:
        slug = re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")
        tip = CHIP_GLOSS.get(c)
        attr = f' title="{html.escape(tip)}"' if tip else ""
        out.append(f'<span class="chip chip--{slug}"{attr}>{html.escape(c)}</span>')
    return "".join(out)


def search_description(e):
    """A distinct, useful meta description for every entry.

    Was: the epithet — which meant 460 stub pages all shared the description
    "unresearched" and 17 audit pages shared "audit verdict". Duplicate
    descriptions are a bad search signal and a useless snippet; a reader
    scanning results deserves to know what they are about to open.
    """
    name = e["display_name"]
    grade = e.get("grade", "stub")
    epithet = e.get("epithet", "")

    # best snippet available: the retelling's opening line
    r = e.get("retelling")
    if r:
        first = re.split(r"(?<=[.!?])\s", r["body"].strip())[0]
        first = re.sub(r"[*_#]", "", first).strip()
        if 40 <= len(first) <= 200:
            return first

    if grade == "audit":
        return (f"{name} could not be traced to a source this reference accepts. "
                f"What the name rests on, and what would settle it.")
    if grade == "name-only":
        label = f"{name} — {epithet}" if epithet else name
        return f"{label}. Limited evidence. See the dated source and its context."
    if grade == "stub":
        if "searched-not-found" in (e.get("chips") or []):
            return f"{name} remains unverified. See the sources searched and the open questions."
        return f"{name} awaits review. The census claim is unverified."
    return f"{name} — {epithet}." if epithet else name


# Spelling-variant entries ("Satis — see Satet") mapped to the entry they
# defer to, and the reverse: every variant spelling a real entry answers to.
# Filled in main(); see resolve_variants().
VARIANT_OF: dict[str, str] = {}
VARIANT_NAMES: dict[str, list[str]] = {}


def resolve_variants(entries):
    """Match each 'see X' entry to the entry it points at.

    Some entries exist only to say that a spelling is really another
    god — Satis is Satet, Anuket is Anqet. They are the
    spellings a reader is most likely to arrive with, so the pages earn their
    place; but as far as a search engine is concerned they are near-empty
    duplicates of the real entry, competing with it for the same name. Linking
    them in both directions fixes both halves: the variant page defers by
    canonical URL, and the real entry claims the spelling as its own.
    """
    by_slug = {e["slug"]: e for e in entries}
    VARIANT_OF.clear()
    VARIANT_NAMES.clear()
    for e in entries:
        epithet = str(e.get("epithet") or "").strip()
        match = re.match(r"^see\s+(.+?)\.?$", epithet, re.I)
        if not match:
            continue
        target_slug = re.sub(r"[^a-z0-9]+", "-", match.group(1).lower()).strip("-")
        if target_slug not in by_slug or target_slug == e["slug"]:
            continue
        VARIANT_OF[e["slug"]] = target_slug
        VARIANT_NAMES.setdefault(target_slug, []).append(e["display_name"])


# `also_known_as` is prose, not a list: "Naville, **Mehurt**. **Methyer**
# (Μεθυερ) in **Plutarch**. Budge translates the name..." — spellings,
# commentary, and the scholars who wrote them down, in one string. These are
# the things that come out of it looking like a name but are not one.
_NAME_STOPWORDS = {
    "a", "an", "and", "as", "at", "beside", "by", "counterpart", "element",
    "entirely", "even", "extended", "feminine", "for", "form", "forms",
    "fuller", "gives", "he", "her", "him", "his", "in", "is", "it", "list",
    "masculine", "name", "names", "of", "one", "or", "other", "paired",
    "reads", "root", "same", "second", "see", "she", "spelling", "spellings",
    "stands", "substitute", "text", "texts", "that", "the", "this", "to",
    "translates", "transliterates", "usually", "varies", "vary", "was",
    "were", "which", "who", "whom", "with", "writes",
}
# Scholars and classical authors get named beside the spellings they recorded.
_SOURCE_AUTHORS = {
    "breasted", "budge", "erman", "griffith", "herodotus", "mariette",
    "maspero", "naville", "petrie", "plutarch",
}
_LANGUAGE_LABEL = re.compile(
    r"^(coptic|greek|latin|demotic|hebrew|akkadian|hieratic|arabic|ptolemaic)\s+",
    re.I,
)
_NOT_IN_A_NAME = re.compile(r'["“”«»?!:;]|\.(\s|$)')


def _is_non_latin(token):
    """True if the token is written in Greek or Coptic.

    Deliberately not "has a diacritic": transliterations like sṯt and ꜣst are
    Latin script with Egyptological marks, and pairing one of those with a
    plain spelling is normal rather than a sign of two names run together.
    """
    return any(
        0x370 <= ord(ch) <= 0x3FF or 0x2C80 <= ord(ch) <= 0x2CFF
        for ch in token
    )


def _as_name(token):
    """Return `token` if it reads as a name, else None."""
    token = _LANGUAGE_LABEL.sub("", str(token)).strip(" *_—–-·,")
    # The sentence's own full stop is not part of the last name in it.
    token = token.rstrip(".").strip()
    if not token or _NOT_IN_A_NAME.search(token):
        return None
    words = token.split()
    if len(words) > 3:
        return None
    if any(w.strip(",.").lower() in _NAME_STOPWORDS | _SOURCE_AUTHORS for w in words):
        return None
    # Names are capitalised. The exception is a single-token transliteration
    # or non-Latin spelling — ꜣst, sṯt, ⲛⲟⲩⲛ — which carries marks no English
    # word does, and is exactly the form a citation-minded reader searches.
    if not token[0].isupper() and not (
        len(words) == 1 and re.search(r"[^\Wa-z]", token, re.UNICODE)
    ):
        return None
    return token


def alternate_names(e):
    """Every spelling this god is findable under.

    Egyptian names reach a reader through several centuries of competing
    transliteration — wsjr, Asar, Ausar, Usir, Wesir, Ὄσιρις — and which one
    someone types says more about which book they read than about the god.
    The entry answers to exactly one of them unless the rest are declared.
    """
    names, seen = [], {str(e["display_name"]).casefold()}

    def add(value):
        value = str(value).strip(" *_—-·")
        if value and value.casefold() not in seen:
            seen.add(value.casefold())
            names.append(value)

    # The transliterated headword ("wsjr") — how the name is actually written
    # in Egyptological citation, and unsearchable anywhere else on the page.
    add(e.get("headword") or "")

    for raw in e.get("also_known_as") or []:
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", str(raw))
        text = re.sub(r"\s*\([^)]*\)", "", text)
        # Commentary runs on past the first sentence, so each sentence is read
        # on its own terms rather than as one long list of candidates.
        for sentence in re.split(r"(?<=\.)\s+", text):
            # Bolding is how the corpus marks a spelling inside prose. Where
            # it is used, those tokens are the names; the comma-separated
            # fragments are still read too, since a sentence often mixes
            # "**Saa**, Sa" — one marked, one not.
            for bold in re.findall(r"\*\*([^*]+)\*\*", sentence):
                for piece in re.split(r"[;,]", bold):
                    if name := _as_name(piece):
                        add(name)
            plain = re.sub(r"[*_]", "", sentence)
            for piece in re.split(r"[;,]", plain):
                if name := _as_name(piece):
                    # "Ⲟⲩⲥⲓⲣⲉ Usire" is one Coptic spelling and its
                    # romanization sitting side by side, not a two-word name.
                    # Anything that changes script mid-token is really two.
                    parts = name.split()
                    if len(parts) == 2 and _is_non_latin(parts[0]) != _is_non_latin(parts[1]):
                        for part in parts:
                            add(part)
                    else:
                        add(name)

    for variant in VARIANT_NAMES.get(e["slug"], []):
        add(variant)

    return names


def website_node():
    node = {
        "@type": "WebSite",
        "@id": f"{BASE_URL}/#website",
        "name": SITE_TITLE,
        "description": TAGLINE,
        "inLanguage": "en",
        "license": "https://creativecommons.org/licenses/by-sa/4.0/",
    }
    if BASE_URL:
        node["url"] = f"{BASE_URL}/"
    return node


def breadcrumb_node(trail):
    """A BreadcrumbList from [(name, path), …], root first."""
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name,
             "item": f"{BASE_URL}{path}"}
            for i, (name, path) in enumerate(trail, start=1)
        ],
    }


def json_ld(graph):
    payload = json.dumps({"@context": "https://schema.org", "@graph": graph},
                         ensure_ascii=False, separators=(",", ":"))
    # A literal </script> in a name would close the tag early and take the
    # whole graph down with it.
    return ('<script type="application/ld+json">'
            + payload.replace("</", "<\\/") + "</script>")


# Where a non-entry page sits, for its breadcrumb. Longest prefix wins.
SECTION_PARENTS = [
    ("/source/", ("Sources", "/sources/")),
    ("/god/", ("All entries", "/gods/")),
]


def page_structured_data(path, full_title, description, short_title):
    """WebPage + breadcrumb graph for any page that has no richer one."""
    if path == "/":
        return json_ld([website_node()])

    trail = [("Home", "/")]
    for prefix, parent in SECTION_PARENTS:
        if path.startswith(prefix) and path != prefix:
            trail.append(parent)
            break
    trail.append((short_title, path))

    return json_ld([
        website_node(),
        breadcrumb_node(trail),
        {
            "@type": "WebPage",
            "@id": f"{BASE_URL}{path}#page",
            "url": f"{BASE_URL}{path}",
            "name": full_title,
            "description": description,
            "inLanguage": "en",
            "isPartOf": {"@id": f"{BASE_URL}/#website"},
            "license": "https://creativecommons.org/licenses/by-sa/4.0/",
        },
    ])


def structured_data(e=None, path="/", trail=None):
    """JSON-LD for a page. Search engines use it for the result card and to
    work out which real-world thing the page is about; nothing on the page
    depends on it.

    For an entry the graph carries two nodes that matter. The Article is the
    page. The DefinedTerm is the *god* — it declares that this URL is where
    this name is defined, and it holds every alternate spelling, which is how
    a search for a transliteration or a Greek form arrives at the right entry.
    """
    if not e:
        graph = [website_node()]
        if trail:
            graph.append(breadcrumb_node(trail))
        return json_ld(graph)

    url = f"{BASE_URL}{path}"
    canonical_slug = VARIANT_OF.get(e["slug"], e["slug"])
    canonical_url = f"{BASE_URL}/god/{canonical_slug}/"
    article_id, term_id = f"{url}#article", f"{canonical_url}#god"
    description = search_description(e)
    card = STATIC / "img" / f"card-{e['slug']}.jpg"
    image = f"{BASE_URL}/static/img/card-{e['slug']}.jpg" if card.exists() and not hold_reason(e) else None

    article = {
        "@type": "Article",
        "@id": article_id,
        "url": url,
        "headline": e["display_name"],
        "description": description,
        "inLanguage": "en",
        "isPartOf": {"@id": f"{BASE_URL}/#website"},
        "mainEntity": {"@id": term_id},
        "license": "https://creativecommons.org/licenses/by-sa/4.0/",
        "isAccessibleForFree": True,
    }
    # The real drafting date, not today's. Stamping every page with the build
    # date claims the whole corpus was rewritten this morning, every morning.
    if e.get("status_date"):
        article["dateModified"] = e["status_date"]
    if image:
        article["image"] = image

    graph = [website_node()]
    if trail:
        graph.append(breadcrumb_node(trail))
    graph.append(article)

    # A variant spelling defers to the real entry rather than declaring a
    # rival definition of the same god.
    if e["slug"] not in VARIANT_OF:
        term = {
            "@type": "DefinedTerm",
            "@id": term_id,
            "name": e["display_name"],
            "url": canonical_url,
            "inDefinedTermSet": {
                "@type": "DefinedTermSet",
                "@id": f"{BASE_URL}/gods/#set",
                "name": SITE_TITLE,
                "url": f"{BASE_URL}/gods/",
            },
            "subjectOf": {"@id": article_id},
        }
        if e.get("epithet"):
            term["description"] = e["epithet"]
        alternates = alternate_names(e)
        if alternates:
            term["alternateName"] = alternates
        if image:
            term["image"] = image
        graph.append(term)

    return json_ld(graph)


# Distinct meta descriptions for the section pages. Without these, nine pages
# fall back to the site tagline and share one search snippet — which is both a
# duplicate-content signal and useless to anyone scanning results.
PAGE_DESCRIPTIONS = {
    "/twelfth-division/": "The last hour of the night: the sun-god hauled through the body of a serpent, reborn as Khepera, and handed to Shu in the East.",
    "/hour-names/": "All twelve hours of the night are goddesses with names, and eleven of them are verbs: crushing, repelling, driving back.",
    "/names-of-osiris/": "Two lists, 60 names and 158, thirteen centuries apart — and the point about two-thirds down where they stop being Osiris.",
    "/harper/": "A poem cut into a royal tomb wall, in front of the harper, saying that the tombs of the wise men have fallen down and nobody has ever come back.",
    "/epithet-trap/": "Seven ways a name that is not a god gets into a list of gods: a title, a truncated compound, a place, a verb, a tool, a door.",
    "/metternich/": "Isis and the Seven Scorpions on the Metternich Stele. Two accounts of a child in danger and the spells for relief.",
    "/hall-door/": "After the forty-two judges, the door itself refuses to open: twelve parts of a doorway, each demanding to be told its own name.",
    "/qererts/": "Book of the Dead chapter 168: offerings to the gods of the caverns, sixty-three vignettes, and about twenty named beings the census never had.",
    "/first-division/": "The first hour of the night: nine apes who open gates, twelve goddesses who unfold portals, and the only place in the Amduat where Ra and the gods speak to each other.",
    "/second-division/": "The second hour of the night: four boats carrying the moon, a sistrum, a lizard and an ear of wheat — and the blessing that your soul stay attached to you.",
    "/third-division/": "The third hour of the night, when the sun-god travels in convoy and tows Osiris — four boats, fifty-two gods, and the hour that takes souls apart.",
    "/fourth-division/": "The fourth hour of the night: the river stops, the boat crosses Seker's sand, and the dead take a diagonal corridor of their own.",
    "/fifth-division/": "The fifth hour of the night: Seker's hidden oval, and a lake whose waters are \"like unto fire to those who are in them.\"",
    "/sixth-division/": "Midnight: the sun reaches the body of Osiris, and the book stops to tell the living reader exactly what knowing it is worth.",
    "/seventh-division/": "The seventh hour of the night: Apep staked with six knives, and the only hour where the sun-boat moves by spoken magic rather than by rowing.",
    "/eighth-division/": "Ten sealed Circles in the eighth hour of the night, and what "
                         "the gods shut inside them sound like from outside.",
    "/ninth-division/": "Twelve goddesses who exist only when spoken to, and twelve "
                        "cobras mounted on weaving looms breathing fire.",
    "/seven-hathors/": "Seven goddesses who arrive at a birth and announce how the child "
                       "will die \u2014 and the four named midwives they replaced.",
    "/": "A verifiable reference to the gods, demons and named dead of ancient Egypt. "
         "Every entry graded by how much evidence actually survives.",
    "/hours/": "The sun god travels the underworld hour by hour: the twelve divisions of "
               "the Amduat, their gates, and what waits in each one.",
    "/assessors/": "The forty-two judges of the Egyptian dead \u2014 each named, each from a real "
                   "town, each owning exactly one sin. A moral code delivered as a roll-call.",
    "/method/": "How this reference works: the six research grades, the period badges, the "
                "sourcing tiers, and why public-domain Egyptology is a problem.",
    "/audit/": "Seventeen names that could not be traced to a source we accept \u2014 kept, "
               "investigated and given a verdict rather than quietly deleted.",
    "/gods/": "Every name in this reference, A to Z, filterable by how well researched each "
              "one is.",
    "/sources/": "Every source cited here, and \u2014 for each one \u2014 exactly which claims "
                 "would need re-sourcing if it were withdrawn.",
    "/changelog/": "Research grades over time. A grade rises only when new evidence is found, "
                   "so this records the reference becoming better evidenced.",
    "/ogdoad/": "The other Egyptian creation \u2014 eight primeval gods at Hermopolis: water, "
                "boundlessness, darkness and rest, and the argument over whether they were "
                "ever real.",
    "/four-sons/": "The Four Sons of Horus in funerary spells and on canopic jars. Compare their names, heads and protective roles across periods.",
    "/pe-and-nekhen/": "The Souls of Pe and Nekhen in funeral texts and royal ceremonies. Compare the divine names, places and figures in each source.",
    "/tenth-division/": "The tenth hour of the night: five lakes of the drowned, and a promise that their flesh will not decay.",
    "/eleventh-division/": "Four companies of four gods in the eleventh hour of the night \u2014 "
                           "crowned, uncrowned, and serving an indefinite sentence.",
    "/aai/": "A divine group that the sources do not support \u2014 what the aggregate list "
             "claims, what Budge actually says, and why the page stays.",
    "/theban-triad/": "Amun, Mut and Khonsu \u2014 the most powerful family in Egypt, and "
                      "an assembled one. How Thebes borrowed an antiquity it did not have.",
    "/ennead/": "Nine gods, four generations, one origin \u2014 the oldest organised theology "
                "in Egypt, and the first structure in this reference to be complete.",
    "/akhemu-seku/": "The imperishable stars \u2014 twelve gods with paddles who row the sun "
                     "toward dawn, and twelve goddesses who establish time while towing it.",
    "/her-hequi/": "Four sovereign chiefs in the fifth hour of the night whose job is to "
                   "provide food \u2014 three carry emblems of rule, and the fourth carries a tree.",
    "/hours-of-day-and-night/": "Twelve gods who hold the hours \u2014 the same twelve by day "
                                "and by night, walking a guard rota around Osiris that never ends.",
    "/thoueris-twelve/": "A divine group with two surviving names and ten missing ones \u2014 "
                        "what was searched, what was found, and why the page stays.",
    "/gates-of-osiris/": "Seven halls and ten pylons on the road to Osiris, and the "
                         "thirty-one named officers who staff them. Passing is a matter of "
                         "knowing names.",
    "/elephantine-triad/": "Khnum, Satet and Anqet at the First Cataract \u2014 a potter, a "
                           "star, and a Nubian goddess, on Egypt\u2019s southern border.",
    "/rival-creations/": "Five Egyptian cities each claimed their god made the world. "
                         "They cannot all be right \u2014 and the competition is the system.",
    "/maintenance/": "Egypt has no finished creation. The sun is rowed and towed, order is "
                     "propped up nightly, and time is made by the crew that hauls the boat.",
    "/foreign-gods/": "Eight divinities in Egyptian settings, from a royal letter about Shaushka of Nineveh to Astarte in the tale of the Sea.",
    "/domestic-pantheon/": "Four gods with no temple, no priesthood and no festival \u2014 who "
                           "between them staffed the most dangerous hour of an ordinary life.",
    "/plates/": "Genuine period images of the Egyptian gods \u2014 papyri, statues, temple "
                "photographs \u2014 all public domain, each naming its source.",
    "/404.html": "That page is not here. Search the corpus, or start from the twelve hours, "
                 "the bench of forty-two, or the plates.",
}


# ---------------------------------------------------------------- shell

def shell(title, body, *, desc="", cls="", active="", path="/", image="",
          search=True, jsonld="", canonical_path=None):
    nav = [("/", "Home"), ("/gods/", "All entries"),
           ("/hours/", "The Twelve Hours"), ("/assessors/", "The Forty-Two"),
           ("/plates/", "Plates"), ("/method/", "Method")]
    links = "".join(
        f'<a href="{href}"{" class=\'is-active\'" if active == href else ""}>{label}</a>'
        for href, label in nav
    )
    description_text = desc or PAGE_DESCRIPTIONS.get(path) or TAGLINE
    description = html.escape(description_text)
    full_title = f"{title} — {SITE_TITLE}" if title != "Home" else SITE_TITLE

    # Entry pages pass their own graph in. Everything else — the home page,
    # the thematic essays, the source pages — had no structured data at all,
    # so nothing told a crawler how the site fits together or where a given
    # essay sits inside it.
    if not jsonld:
        jsonld = page_structured_data(path, full_title, description_text, title)

    robots = '<meta name="robots" content="noindex">\n' if NOINDEX else ""
    # A spelling-variant page points its canonical at the entry it defers to,
    # so the two do not compete for the same name in search results.
    canonical = (f'<link rel="canonical" href="{BASE_URL}{canonical_path or path}">\n'
                 if BASE_URL else "")
    og_url = f'<meta property="og:url" content="{BASE_URL}{path}">' if BASE_URL else ""
    og_image = ""
    if image and BASE_URL:
        og_image = (f'<meta property="og:image" content="{BASE_URL}{image}">\n'
                    f'<meta name="twitter:image" content="{BASE_URL}{image}">\n'
                    f'<meta name="twitter:card" content="summary_large_image">\n')
    elif image:
        og_image = '<meta name="twitter:card" content="summary_large_image">\n'

    # The search box lives in the masthead on every page. The transliteration
    # standard only pays off through search, so a reader arriving on a deep page
    # must be able to look something up without going home first.
    searchbox = ""
    if search:
        searchbox = """
    <form class="msearch" role="search" onsubmit="return false">
      <label class="visually-hidden" for="q">Search the corpus</label>
      <input id="q" type="search" autocomplete="off" placeholder="Search any name…">
      <div id="results" class="search__results" hidden></div>
    </form>"""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{description}">
{robots}{canonical}<meta property="og:type" content="{'article' if path.startswith('/god/') else 'website'}">
<meta property="og:title" content="{html.escape(full_title)}">
<meta property="og:description" content="{description}">
<meta property="og:site_name" content="{SITE_TITLE}">
{og_url}
{og_image}{jsonld}
<link rel="icon" href="/static/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{assetv('/static/css/main.css')}">
</head>
<body class="{cls}">
<a class="skip" href="#main">Skip to content</a>
<header class="masthead">
  <div class="masthead__inner">
    <a class="wordmark" href="/">
      {inline_svg("mark-feather.svg", "wordmark__mark")}
      <span class="wordmark__text">The Egyptian God Corpus</span>
    </a>
    <nav class="nav">{links}</nav>{searchbox}
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="footer">
  <div class="footer__inner">
    <p><strong>Every claim here is traceable, or it is marked as not.</strong>
       Primary texts are public domain. Prose and new art are
       <a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="license">CC BY-SA 4.0</a>.
       Historical <a href="/plates/">plates</a> carry their own public-domain terms.</p>
    <p class="footer__meta">The census of names audited here is derived from
       <a href="https://en.wikipedia.org/wiki/List_of_Egyptian_deities" rel="noopener">English
       Wikipedia, <em>List of Egyptian deities</em></a> (CC BY-SA 4.0), retrieved 2026-07-28 —
       used to establish that a name is in circulation, never that a god is attested.</p>
    <p class="footer__meta">Generated {date.today().isoformat()} ·
       <a href="/method/">How this reference works</a> ·
       <a href="/audit/">Provenance audit</a> ·
       <a href="/sources/">Sources</a> ·
       <a href="/changelog/">Changelog</a> ·
       <a href="/plates/">Plates</a></p>
  </div>
</footer>
<script src="{assetv('/static/js/search.js')}" defer></script>
<script src="{assetv('/static/js/site.js')}" defer></script>
</body>
</html>
"""


WRITE_STATS = {"written": 0, "unchanged": 0}


def write(path_parts, content):
    """Write only on real change.

    Rewriting every page each build meant ~560 files got a new mtime per run,
    and this tree is iCloud-synced — that churn is what produced conflict
    copies. Comparing first costs a read and saves a sync.
    """
    out = DIST.joinpath(*path_parts)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "index.html"
    if target.exists() and target.read_text() == content:
        WRITE_STATS["unchanged"] += 1
        return
    target.write_text(content)
    WRITE_STATS["written"] += 1


# ------------------------------------------------------------ markdown pages

# Long-form pages that are authored as markdown in pages/ rather than generated
# from JSON. The hours and assessors pages predate this and are still rendered
# from data; anything essay-shaped should come through here instead.
DOC_PAGES = {
    "the-ogdoad-of-hermopolis": ("/ogdoad/", "The Ogdoad of Hermopolis", "page-ogdoad"),
    "the-seven-hathors": ("/seven-hathors/", "The Seven Hathors", "page-seven-hathors"),
    "the-ninth-division-companies": ("/ninth-division/", "The Ninth Division", "page-ninth-division"),
    "the-gods-of-the-qererts": ("/qererts/", "The Gods of the Qererts", "page-qererts"),
    "the-door-of-the-hall-of-two-truths": ("/hall-door/", "The Door of the Hall of Two Truths", "page-hall-door"),
    "the-epithet-trap": ("/epithet-trap/", "The Epithet Trap", "page-epithet-trap"),
    "the-metternich-stele": ("/metternich/", "The Metternich Stele", "page-metternich"),
    "the-song-of-the-harper": ("/harper/", "The Song of the Harper", "page-harper"),
    "the-names-of-osiris": ("/names-of-osiris/", "The Names of Osiris", "page-names-of-osiris"),
    "the-names-of-the-hours": ("/hour-names/", "The Names of the Hours", "page-hour-names"),
    "the-first-division": ("/first-division/", "The First Division", "page-first-division"),
    "the-second-division": ("/second-division/", "The Second Division", "page-second-division"),
    "the-third-division": ("/third-division/", "The Third Division", "page-third-division"),
    "the-twelfth-division": ("/twelfth-division/", "The Twelfth Division", "page-twelfth-division"),
    "the-fourth-division": ("/fourth-division/", "The Fourth Division", "page-fourth-division"),
    "the-fifth-division": ("/fifth-division/", "The Fifth Division", "page-fifth-division"),
    "the-sixth-division": ("/sixth-division/", "The Sixth Division", "page-sixth-division"),
    "the-seventh-division": ("/seventh-division/", "The Seventh Division", "page-seventh-division"),
    "the-eighth-division": ("/eighth-division/", "The Eighth Division", "page-eighth-division"),
    "the-four-sons-of-horus": ("/four-sons/", "The Four Sons of Horus", "page-sons"),
    "the-souls-of-pe-and-nekhen": ("/pe-and-nekhen/", "The Souls of Pe and Nekhen", "page-souls"),
    "the-tenth-division": ("/tenth-division/", "The Tenth Division", "page-tenth-division"),
    "the-companies-of-the-eleventh-division": ("/eleventh-division/", "The Companies of the Eleventh Division", "page-eleventh"),
    "the-aai": ("/aai/", "The Aai", "page-aai"),
    "the-theban-triad": ("/theban-triad/", "The Theban Triad", "page-triad"),
    "the-triad-of-elephantine": ("/elephantine-triad/", "The Triad of Elephantine", "page-eletriad"),
    "the-rival-creations": ("/rival-creations/", "The Rival Creations", "page-rivals"),
    "the-foreign-gods": ("/foreign-gods/", "The Foreign Gods", "page-foreign"),
    "the-domestic-pantheon": ("/domestic-pantheon/", "The Domestic Pantheon", "page-domestic"),
    "maintenance-not-completion": ("/maintenance/", "Maintenance, Not Completion", "page-maint"),
    "the-ennead": ("/ennead/", "The Ennead", "page-ennead"),
    "the-akhemu-seku": ("/akhemu-seku/", "The Akhemu-seku", "page-akhemu"),
    "the-her-hequi": ("/her-hequi/", "The Her-Hequi", "page-herhequi"),
    "the-hours-of-the-day-and-night": ("/hours-of-day-and-night/", "The Hours of the Day and Night", "page-hours12"),
    "the-twelve-thoueris-goddesses": ("/thoueris-twelve/", "The Twelve Thoueris Goddesses", "page-thoueris"),
    "the-gate-deities-of-the-underworld": ("/gates-of-osiris/", "The Gate Deities of the Underworld", "page-gates"),
}


def render_doc_page(slug):
    """Render pages/<slug>.md. Returns None if the file is absent."""
    src = ROOT / "pages" / f"{slug}.md"
    if not src.exists():
        return None
    route, title, cls = DOC_PAGES[slug]
    text = src.read_text()

    # Strip the H1 — the shell supplies the page heading — and pull the status
    # line out of the body so it can be styled as a standfirst.
    lines = text.split("\n")
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    standfirst = ""
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and lines[0].startswith("**Status:**"):
        standfirst = f'<p class="doc__status">{md.inline(lines.pop(0))}</p>'

    body = f'''
<article class="doc">
  <h1>{html.escape(title)}</h1>
  {standfirst}
  <div class="doc__body">{md.render(chr(10).join(lines))}</div>
</article>
'''
    return shell(title, body, cls=cls, path=route)


# ---------------------------------------------------------------- entry page

def meta_row(label, value):
    return f'<div class="meta__row"><dt>{label}</dt><dd>{value}</dd></div>' if value else ""


# Related lines point at pages and apparatus files as well as at other entries.
# The href is stripped during JSON extraction, so resolve by name here.
RELATED_ROUTES = {
    "the-seven-hathors": "/seven-hathors/",
    "the-ninth-division-companies": "/ninth-division/",
    "the-gods-of-the-qererts": "/qererts/",
    "the-door-of-the-hall-of-two-truths": "/hall-door/",
    "the-epithet-trap": "/epithet-trap/",
    "the-metternich-stele": "/metternich/",
    "the-song-of-the-harper": "/harper/",
    "the-names-of-osiris": "/names-of-osiris/",
    "the-names-of-the-hours": "/hour-names/",
    "the-first-division": "/first-division/",
    "the-second-division": "/second-division/",
    "the-third-division": "/third-division/",
    "the-twelfth-division": "/twelfth-division/",
    "the-fourth-division": "/fourth-division/",
    "the-fifth-division": "/fifth-division/",
    "the-sixth-division": "/sixth-division/",
    "the-seventh-division": "/seventh-division/",
    "the-eighth-division": "/eighth-division/",
    "the-assessors-of-maat": "/assessors/",
    "the-twelve-hours": "/hours/",
    "the-ogdoad-of-hermopolis": "/ogdoad/",
    "the-four-sons-of-horus": "/four-sons/",
    "the-souls-of-pe-and-nekhen": "/pe-and-nekhen/",
    "the-tenth-division": "/tenth-division/",
    "the-companies-of-the-eleventh-division": "/eleventh-division/",
    "the-aai": "/aai/",
    "the-theban-triad": "/theban-triad/",
    "the-triad-of-elephantine": "/elephantine-triad/",
    "the-rival-creations": "/rival-creations/",
    "the-foreign-gods": "/foreign-gods/",
    "the-domestic-pantheon": "/domestic-pantheon/",
    "maintenance-not-completion": "/maintenance/",
    "the-ennead": "/ennead/",
    "the-akhemu-seku": "/akhemu-seku/",
    "the-her-hequi": "/her-hequi/",
    "the-hours-of-the-day-and-night": "/hours-of-day-and-night/",
    "the-twelve-thoueris-goddesses": "/thoueris-twelve/",
    "the-gate-deities-of-the-underworld": "/gates-of-osiris/",
    "master-index": "/gods/",
    "provenance-audit": "/audit/",
    "the-build-brief": None,          # internal production doc — never linked
}

ENTRY_SLUGS = set()
BACKLINKS = {}      # slug -> [(slug, display_name)] of entries pointing at it


def render_entry(e):
    grade = e.get("grade", "stub")
    name = html.escape(e["display_name"])
    headword = e.get("headword")
    epithet = e.get("epithet")

    banner = ""
    if grade == "stub":
        reason = ("The sources searched did not establish the claimed identity."
                  if "searched-not-found" in (e.get("chips") or [])
                  else "This census claim awaits its first review.")
        banner = ('<div class="banner banner--stub"><strong>Unverified.</strong> '
                  f'{reason} Do not cite this entry as evidence for a deity.</div>')
    elif grade == "audit":
        banner = ('<div class="banner banner--audit"><strong>This is an audit record, not a '
                  'god page.</strong> The name could not be traced to a source this reference '
                  'accepts. What follows is the investigation.</div>')
    elif grade == "name-only":
        banner = ('<div class="banner banner--brief"><strong>Limited evidence.</strong> '
                  'The record below identifies what each source establishes.</div>')

    def joined(key, sep):
        return sep.join(md.inline(v) for v in e.get(key, []))

    meta = "".join([
        meta_row("Also known as", joined("also_known_as", "; ")),
        meta_row("Domains", joined("domains", ", ")),
        meta_row("Cult centres", joined("cult_centres", " · ")),
        meta_row("Iconography", md.inline(e["iconography"]) if e.get("iconography") else ""),
        meta_row("Family", joined("family", " · ")),
    ])
    meta_block = f'<dl class="meta">{meta}</dl>' if meta else ""

    # prose sections, in canonical order first, then anything else
    sections = e.get("sections", {})
    ordered = [k for k in SECTION_ORDER if k in sections]
    ordered += [k for k in sections if k not in ordered]
    prose = "".join(
        f'<section class="prose-section"><h2>{html.escape(k)}</h2>{md.render(sections[k])}</section>'
        for k in ordered
    )

    # The on-ramp. Sits above everything, in a plainly different voice, and
    # carries its own notice so nobody mistakes it for the attested record.
    retell = ""
    r = e.get("retelling")
    if r:
        note = r["note_override"] or SYNTHESIS_NOTE
        retell = f"""
<section class="retell" aria-labelledby="retell-h">
  <p class="retell__eyebrow">{html.escape(r["eyebrow"])}</p>
  <h2 class="retell__h" id="retell-h">{html.escape(r["heading"])}</h2>
  <div class="retell__note">{md.render(note)}</div>
  <div class="retell__body">{md.render(r["body"])}</div>
</section>"""

    claims = ""
    if e.get("investigated_claims"):
        claims = f"""
<section class="claims" aria-labelledby="claims-h">
  <h2 id="claims-h">Investigated claims</h2>
  <p class="claims__flag">Working material — not established fact.</p>
  {md.render(e["investigated_claims"]["body"])}
</section>"""

    att = e.get("attestations", [])
    att_block = ""
    if att:
        rows = "".join(
            f'<tr><td><a href="/source/{html.escape(a["source"].strip("[]`"))}/">'
            f'<code>{html.escape(a["source"])}</code></a></td>'
            f'<td>{html.escape(a["locus"])}</td><td>{html.escape(a["attests"])}</td></tr>'
            for a in att
        )
        att_block = f"""
<section class="record">
  <h2>The record</h2>
  <p class="record__intro">Every claim above traces to a row here. Source, exact place in
     that source, and what it actually supports.</p>
  <div class="table-scroll"><table class="record__table">
    <thead><tr><th>Source</th><th>Locus</th><th>Attests</th></tr></thead>
    <tbody>{rows}</tbody>
  </table></div>
</section>"""
    elif grade in ("audit", "stub"):
        att_block = ('<section class="record record--empty"><h2>The record</h2>'
                     '<p>No confirmed attestation recorded for this claim.</p></section>')

    def bullets(key, title, cls):
        items = e.get(key) or []
        if not items:
            return ""
        lis = "".join(f"<li>{md.inline(i)}</li>" for i in items)
        return f'<section class="{cls}"><h2>{title}</h2><ul>{lis}</ul></section>'

    sources = bullets("sources", "Sources", "sources")
    threads = bullets("open_threads", "Open questions", "threads")

    # "What links here" — the inverse of the Related line. Standard for a
    # reference work and the graph already exists.
    grp = e.get("group")
    grp_html = ""
    if grp:
        gslug = grp.strip().lower().replace(" ", "-")
        groute = RELATED_ROUTES.get(gslug)
        glabel = html.escape(md.PAGE_TITLES.get(gslug, grp.replace("-", " ")))
        if groute:
            grp_html = (f'<p class="entry__group">Part of '
                        f'<a href="{groute}">{glabel}</a>.</p>')

    back = BACKLINKS.get(e["slug"], [])
    backlinks = ""
    if back:
        links = "".join(
            f'<a class="rel" href="/god/{sl}/">{html.escape(nm)}</a>'
            for sl, nm in sorted(back, key=lambda x: x[1])
        )
        backlinks = ('<section class="related related--back"><h2>Linked from</h2>'
                     f'<div class="rel-row">{links}</div></section>')

    related = ""
    if e.get("related"):
        bits = []
        for r in e["related"]:
            slug = re.sub(r"[^a-z0-9]+", "-", r.lower()).strip("-")
            label = html.escape(r.replace("-", " ") if slug in RELATED_ROUTES else r)
            if slug in ENTRY_SLUGS:
                bits.append(f'<a class="rel" href="/god/{slug}/">{label}</a>')
            elif slug in RELATED_ROUTES and RELATED_ROUTES[slug]:
                bits.append(f'<a class="rel rel--page" href="{RELATED_ROUTES[slug]}">{label}</a>')
            # an unresolvable name is dropped rather than linked to a 404
        if bits:
            related = ('<section class="related"><h2>Related</h2>'
                       f'<div class="rel-row">{"".join(bits)}</div></section>')

    # THE TWO-TRACK RULE (00-README; pages/the-build-brief.md §4).
    # Two separate slots, each labelled for what it actually is. New art is
    # drawn from attested iconography and is NEVER presented as an ancient
    # image; historical plates carry their work and date. A generated picture
    # sitting in a slot captioned "historical plate" would be exactly the kind
    # of quiet misattribution this corpus exists to refuse.
    # Tooltips do not exist on touch devices, so the plain-English reading of
    # the grade and the badge is rendered visibly, not hidden behind a hover.
    bits = []
    if grade in GRADE_GLOSS:
        bits.append(GRADE_GLOSS[grade])
    bg = BADGE_GLOSS.get(e.get("badge"))
    if bg:
        # the date range already rides on the badge itself — don't repeat it
        bits.append(bg["short"])
    plain_line = (f'<p class="plainline">{" ".join(bits)}</p>') if bits else ""

    cite_warn = ""
    if grade in ("stub", "audit"):
        cite_warn = ('<p class="cite__warn"><strong>This entry should not be cited as a '
                     'description of a deity.</strong> It records an unverified name and the '
                     'state of the investigation into it.</p>')

    hero = ""
    arts = ""
    if grade in ("full", "partial"):
        slug = e["slug"]
        if not hold_reason(e) and (STATIC / "img" / f"art-{slug}.jpg").is_file():
            art = ILLUSTRATIONS.get(slug, {})
            alt = art.get("alt", f"{e['display_name']} — new art")
            caption = art.get("caption", "Modern illustration created for this reference.")
            new_art = asset(f"art-{slug}.jpg", alt, "", "plate")
            arts = f"""<figure class="entry__art">
      {new_art}
      <figcaption class="entry__art-cap">
        <span class="tracktag tracktag--new">New art</span>
        {html.escape(caption)}
      </figcaption>
    </figure>"""
        pl = PLATE_BY_SLUG.get(slug)
        if pl and (STATIC / "img" / pl["file"]).exists():
            src = (f'<a href="{html.escape(pl["commons_page"])}" rel="noopener">source</a>'
                   if pl.get("commons_page") else "")
            arts += f"""
    <figure class="entry__art entry__art--plate">
      {asset(pl["file"], f"{e['display_name']} — {pl['caption']}", "", "plate")}
      <figcaption class="entry__art-cap">
        <span class="tracktag tracktag--plate">Historical plate</span>
        {html.escape(pl["caption"])}.
        {html.escape(pl["licence"])} · {src}
      </figcaption>
    </figure>"""

    if arts:
        hero = f'<div class="entry__arts">{arts}</div>'

    head_bits = f'<span class="entry__headword">{html.escape(headword)}</span>' if headword else ""

    hg = HIERO_BY_SLUG.get(e["slug"])
    glyph_block = ""
    if hg:
        signs = " · ".join(html.escape(x) for x in hg["signs"])
        flag = "" if HIERO_VERIFIED else (
            '<span class="glyphs__flag" title="Entered from the conventional writing; '
            'awaiting confirmation against a printed sign list">unverified</span>')
        glyph_block = f"""
      <div class="glyphs">
        <span class="glyphs__signs" lang="egy" aria-label="Hieroglyphic writing of {html.escape(e['display_name'])}">{hg['glyphs']}</span>
        <span class="glyphs__gloss">{signs}{flag}</span>
      </div>"""
    epi = f'<p class="entry__epithet">{html.escape(epithet)}</p>' if epithet else ""

    body = f"""
<article class="entry entry--{grade}">
  <header class="entry__head">
    <div class="entry__headtext">
      <div class="entry__pills">{grade_pill(grade, big=True)}{badge_pill(e.get("badge"))}{chip_pills(e.get("chips"))}</div>
      {plain_line}
      <h1 class="entry__name">{name} {head_bits}</h1>
      {epi}
      {glyph_block}
      {banner}
      {grp_html}
      {meta_block}
    </div>
    {hero}
  </header>
  {retell}
  <div class="entry__body">
    {prose}
    {claims}
  </div>
  {att_block}
  {sources}
  {threads}
  {related}
  {backlinks}
  <section class="cite">
    <h2>Cite this entry</h2>
    <p class="cite__grade">Research grade: {grade_pill(grade)} — {html.escape(GRADES.get(grade, ("", "", ""))[2])}</p>
    {cite_warn}
    <p class="cite__line"><code>"{html.escape(e["display_name"])}", <em>{SITE_TITLE}</em>,
       graded {html.escape(grade)}, retrieved {date.today().isoformat()}.</code></p>
  </section>
</article>"""
    card = f"/static/img/card-{e['slug']}.jpg"
    has_card = not hold_reason(e) and (STATIC / "img" / f"card-{e['slug']}.jpg").exists()
    path = f"/god/{e['slug']}/"
    variant_target = VARIANT_OF.get(e["slug"])
    trail = [("Home", "/"), ("All entries", "/gods/"),
             (e["display_name"], path)]
    return shell(e["display_name"], body, desc=search_description(e), cls="page-entry",
                 path=path, image=card if has_card else "",
                 canonical_path=f"/god/{variant_target}/" if variant_target else None,
                 jsonld=structured_data(e, path, trail))


# ---------------------------------------------------------------- home

def render_home(entries, grades):
    total = len(entries)
    # Featured on the home page = researched AND actually illustrated.
    #
    # Fifty of the researched gods have no attested appearance, so their art was
    # deliberately never commissioned (see the held table in CODEX-ASSET-PROMPT.md).
    # Showing them here rendered fifty empty tiles among ninety-one pictures — 35% of the
    # front door reading as broken images, whatever the placeholder said. The blank is an
    # honest finding on the god's own page, where there is text around it to explain it;
    # on a showcase grid it is just a hole (C484).
    #
    # They lose nothing: every one stays in /gods/, in search, and in its own entry.
    _has_art = {f.stem[5:] for f in (STATIC / "img").glob("card-*")}
    featured = [e for e in entries
                if e["slug"] in _has_art and not hold_reason(e)]
    featured.sort(key=lambda e: (e.get("grade") != "full", e["display_name"]))

    cards = "".join(f"""
<a class="godcard" href="/god/{e['slug']}/">
  <div class="godcard__art">{asset(f"card-{e['slug']}.jpg", e['display_name'], "", "card")}</div>
  <div class="godcard__text">
    <h3>{html.escape(e['display_name'])}</h3>
    <p>{html.escape(e.get('epithet', ''))}</p>
    <div class="godcard__pills">{grade_pill(e.get('grade'))}{badge_pill(e.get('badge'))}</div>
  </div>
</a>""" for e in featured)

    counts = "".join(
        f'<li class="tally__item"><span class="tally__n">{grades.get(g, 0)}</span>'
        f'{grade_pill(g)}'
        f'<span class="tally__why">{html.escape(GRADE_GLOSS.get(g, ""))}</span></li>'
        for g in GRADES
    )

    body = f"""
<section class="hero">
  <div class="hero__art">{asset("hero-horizon.jpg", "The Nile horizon at first light", "", "hero", eager=True)}</div>
  <div class="hero__inner">
    <h1 class="hero__title">The Egyptian God Corpus</h1>
    <p class="hero__tagline">{TAGLINE}</p>
    <form class="search" role="search" onsubmit="return false">
      <label class="visually-hidden" for="q">Search the corpus</label>
      <input id="q" type="search" autocomplete="off" placeholder="Search any name — Osiris, Auset, wsjr, Djehuty…">
      <div id="results" class="search__results" hidden></div>
    </form>
    <p class="hero__hint">Every spelling is indexed. Type <em>Auset</em> and you will land on Isis.</p>
  </div>
</section>

<section class="tally">
  <div class="tally__inner">
    <h2 class="tally__h">The state of this corpus, stated plainly</h2>
    <p class="tally__lede">Most references present every name with equal confidence. That is not
       possible honestly. {total} entries, graded by how much evidence actually survives —
       and a grade rises only when a new attestation is found, never by writing more.</p>
    <ul class="tally__list">{counts}</ul>
    <a class="more" href="/method/">How the grades work →</a>
  </div>
</section>

<section class="gateways">
  <a class="gateway gateway--hours" href="/hours/">
    <div class="gateway__art">{asset("gate-hours.jpg", "The twelve hours of the night", "", "gate")}</div>
    <div class="gateway__text">
      <h2>The Twelve Hours</h2>
      <p>Every night the sun dies and has to be carried through twelve hours of hostile
         country. Descend with it, hour by hour, and come out at dawn.</p>
    </div>
  </a>
  <a class="gateway gateway--bench" href="/assessors/">
    <div class="gateway__art">{asset("gate-bench.jpg", "The bench of forty-two judges", "", "gate")}</div>
    <div class="gateway__text">
      <h2>The Bench of Forty-Two</h2>
      <p>A moral code delivered as a roll-call. Forty-two judges, each from a real town,
         each owning exactly one offence.</p>
    </div>
  </a>
  <a class="gateway gateway--audit" href="/audit/">
    <div class="gateway__art">{asset("gate-audit.jpg", "The provenance audit", "", "gate")}</div>
    <div class="gateway__text">
      <h2>The Audit</h2>
      <p>Seventeen names that could not be traced. We kept them, and wrote down exactly
         what they rest on. Showing the seams is the point.</p>
    </div>
  </a>
</section>

<section class="essays">
  <h2 class="essays__h">What the corpus concluded</h2>
  <p class="essays__note">Two arguments the material kept making. Both are synthesis
     across many entries, and both cite the pages they are built from.</p>
  <div class="essays__row">
    <a class="essay" href="/maintenance/">
      <h3>Maintenance, not completion</h3>
      <p>Egypt has no finished creation. The sun is rowed <em>and</em> towed, right order
         is propped up nightly by gods who cannot leave, and time itself is made by the
         crew hauling the boat.</p>
    </a>
    <a class="essay" href="/rival-creations/">
      <h3>The rival creations</h3>
      <p>Five cities each claimed their god made the world, and none of the accounts
         agree. Nothing was ever retracted — the competition is the system.</p>
    </a>
  </div>
</section>

<section class="featured">
  <h2 class="featured__h">Researched entries</h2>
  <p class="featured__note">Each carries its grade. <span class="grade grade--full"><span class="grade__sym">●</span><span class="grade__label">full</span></span> means multiple attestations across periods; <span class="grade grade--partial"><span class="grade__sym">◐</span><span class="grade__label">partial</span></span> means genuinely attested but thin or single-period.</p>
  <div class="godgrid">{cards}</div>
  <a class="more" href="/gods/">Browse all {total} entries →</a>
</section>
"""
    return shell("Home", body, cls="page-home", search=False, path="/",
                 image="/static/img/hero-horizon.jpg")


# ---------------------------------------------------------------- hours

# Divisions that now have a written page of their own. The hours page is their hub;
# without this the pages are reachable only from each other (C266).
DIVISION_PAGES = {
    1: ("/first-division/", "The hour of doors — nine apes, twelve portals, and two speeches"),
    2: ("/second-division/", "Four boats — the moon, Hathor, a lizard, and the grain-god"),
    3: ("/third-division/", "The convoy hour — four boats, and Osiris under tow"),
    4: ("/fourth-division/", "No river — Seker's sand, and the road of the dead"),
    5: ("/fifth-division/", "Seker's oval, and the lake that is fire from inside"),
    6: ("/sixth-division/", "Midnight — the body of Osiris, and the price of knowing"),
    7: ("/seventh-division/", "Apep staked and strangled — the hour that runs on magic"),
    8: ("/eighth-division/", "Ten sealed Circles, and what each one sounds like"),
    9: ("/ninth-division/", "The companies of the ninth hour — linen and speech"),
    10: ("/tenth-division/", "Five lakes of the drowned, and flesh that will not decay"),
    11: ("/eleventh-division/", "The pits of fire, and the companies before the boat"),
    12: ("/twelfth-division/", "Through the body of the serpent, and out into the East"),
}


def render_hours(amduat, gates):
    glance = load("hour-glances.json") or {"hours": []}
    glance_by_hour = {g["hour"]: g for g in glance.get("hours", [])}
    gate_by_div = {g["division"]: g["gate_name"] for g in (gates or {}).get("gates", [])}
    rows = ""
    for d in sorted(amduat["divisions"], key=lambda x: x["hour"]):
        h = d["hour"]
        depth = 1 - abs(h - 6.5) / 5.5          # 0 at the ends, 1 in the deep middle
        nm = d.get("division_name") or "not recovered"
        suspect = ' <span class="warn" title="Damaged in the scan">⚠</span>' if d.get("division_name_ocr_suspect") else ""
        gate = gate_by_div.get(h)
        gate_html = f'<p class="hour__gate">Gate of <strong>{html.escape(gate)}</strong></p>' if gate else \
                    '<p class="hour__gate hour__gate--none">Gate not yet placed</p>'
        n = d.get("deity_count") or 0
        pop = (f'<p class="hour__pop"><span>{n}</span> named beings recovered</p>' if n
               else '<p class="hour__pop hour__pop--none">Population not yet recovered</p>')
        dp = DIVISION_PAGES.get(h)
        div_html = (f'<a class="hour__page" href="{dp[0]}">{html.escape(dp[1])} →</a>'
                    if dp else "")
        nxt = (f'<a class="hour__next" href="#hour-{h + 1}">Hour {h + 1} ↓</a>'
               if h < 12 else '<a class="hour__next" href="#dawn">Dawn ↓</a>')
        deep = ' hour--deep' if h in (6, 7) else ''
        gl = glance_by_hour.get(h)
        glance_html = ""
        if gl:
            mark = "" if gl["grounded"] else ' <span class="glance__flag" title="Structural or positional only — not recovered from the source text">position only</span>'
            glance_html = (f'<p class="hour__glance">{html.escape(gl["glance"])}{mark}</p>')
        # The art rides as a background LAYER on the section itself, underneath
        # the depth gradient — so the deeper the hour, the more the gradient
        # buries the image. No extra opacity maths, and the descent still wins.
        bg = ""
        if (STATIC / "img" / f"hour-{h:02d}.jpg").exists():
            bg = f"--hourimg:url(/static/img/hour-{h:02d}.jpg);"

        rows += f"""
<section class="hour{deep}" id="hour-{h}" style="--depth:{depth:.2f};{bg}">
  <div class="hour__inner">
    <p class="hour__n">Hour {h}</p>
    <h2 class="hour__name">{html.escape(nm)}{suspect}</h2>
    {glance_html}
    {gate_html}
    {pop}
    {div_html}
    {nxt}
  </div>
</section>"""

    body = f"""
<section class="pagehead pagehead--dark">
  <div class="pagehead__inner">
    <h1>The Twelve Hours</h1>
    <p class="lede">Every night the sun dies. Getting it back is not automatic — it has to be
       carried through twelve hours of hostile country, challenged at every gate, and at the
       deepest point united with the body of Osiris, which is what regenerates it.</p>
    <p class="lede">This is the closest thing Egyptian religion has to a central drama, and it
       is a religion of <em>maintenance</em> rather than salvation. The world is not waiting for
       an end. It is being kept going, nightly, at cost.</p>
  </div>
</section>
<div class="glancenote">
  <p><strong>The lines in italic are plain English, not translation.</strong> The Egyptian
     names of the twelve divisions — <em>Net-Ra</em>, <em>Metchet-mu-nebt-Tuat</em> — tell a
     newcomer nothing, so each hour carries a sentence saying what is actually happening at
     that point in the night. Where a line rests on the archived source text it is stated
     plainly; where only the position is known, it is marked
     <span class="glance__flag">position only</span>.</p>
</div>
<div class="glancenote">
  <p><strong>Two books, one night.</strong> The <em>Amduat</em> — properly the Book of the
     Hidden Chamber — divides the night into twelve <strong>divisions of the Tuat</strong>,
     each with a name. The <em>Book of Gates</em> covers the same journey but organises it
     around the <strong>gate</strong> that must be passed to enter each division. They are
     not two accounts of different things; they are two treatments of the same night, and
     reading them together is how the geography becomes legible.</p>
  <p>At the deepest point the sun is <strong>united with the body of Osiris</strong>, and
     that union is what regenerates him. Solar and Osirian religion are not competing
     systems here. They are two halves of one mechanism.</p>
</div>
<nav class="hourjump" aria-label="Jump to an hour">
  <span class="hourjump__label">Hour</span>
  {"".join(f'<a href="#hour-{i}">{i}</a>' for i in range(1, 13))}
</nav>
<div class="descent" id="descent">{rows}</div>
<div id="dawn"></div>
<section class="caveat">
  <div class="caveat__inner">
    <h2>What this is, and is not</h2>
    <p>Division names come from Budge's translation of the Book of Am-Tuat (1905); gate names
       from his Book of Gates volume. Both were extracted from OCR of century-old scans, and
       both carry <code>requires_verification</code>. The names are good enough to structure
       this site and to guide research. They are <strong>not yet good enough to cite</strong>.</p>
    <p>The per-hour guardian rosters — several hundred named beings — were deliberately not
       extracted, because at that scan quality the result would have been plausible-looking
       garbage. Recovering them from better images is the highest-yield work outstanding.</p>
  </div>
</section>"""
    return shell("The Twelve Hours", body, cls="page-hours", active="/hours/",
                 path="/hours/", image="/static/img/gate-hours.jpg")


# ---------------------------------------------------------------- assessors

def render_assessors(merged):
    seats = ""
    for a in merged["assessors"]:
        n = a["number"]
        if not a.get("name"):
            seats += f"""
<li class="seat seat--lost" id="seat-{n}" data-n="{n}">
  <span class="seat__n">{n}</span>
  <p class="seat__name">lost in the scan</p>
  <p class="seat__note">Not reconstructed.</p>
</li>"""
            continue
        place = a.get("place")
        place_h = html.escape(place + (f" ({a['place_modern']})" if a.get("place_modern") else "")) if place else None
        sin = html.escape(a["sin_denied"]) if a.get("sin_denied") else None
        warn = ' <span class="warn" title="OCR repair — verify against the plate">⚠</span>' if a.get("ocr_corrected") else ""
        seats += f"""
<li class="seat{' seat--full' if a.get('has_full_record') else ''}" id="seat-{n}" data-n="{n}">
  <span class="seat__n">{n}</span>
  <p class="seat__name"><a href="/god/{a['slug']}/">{html.escape(a['name'])}</a>{warn}</p>
  {f'<p class="seat__place">{place_h}</p>' if place_h else ''}
  {f'<p class="seat__sin">“I have not {sin}.”</p>' if sin else '<p class="seat__sin seat__sin--none">Declaration not yet recovered</p>'}
</li>"""

    body = f"""
<section class="pagehead">
  <div class="pagehead__inner">
    <h1>The Bench of Forty-Two</h1>
    <p class="lede">Before the heart is weighed, the dead must speak — not to the judge, but to
       a bench. Forty-two gods sit in the hall of the Two Truths. The dead person addresses each
       one by name, states where that god comes from, and denies one specific sin.</p>
    <p class="lede">The result is one of the strangest documents in ancient religion: a moral
       code delivered as a roll-call. One judge handles theft. One handles short measure at the
       market. One handles eavesdropping. One handles losing your temper without cause.</p>
    <p class="lede"><strong>Each judge comes from a real town.</strong> The bench is a map of
       Egypt — the judgment of the dead, staffed by delegates from across the country.</p>
  </div>
</section>
<div class="bench-art">{asset("bench-hall.jpg", "The hall of the Two Truths", "", "band")}</div>
<div class="bench-modes">
  <p class="bench-modes__lede">The text is a <strong>sequence</strong> — the dead person
     addresses each judge in turn, by name, and denies one specific sin. Read it that way,
     or see the whole bench at once.</p>
  <button id="start-procession" class="btn btn--primary">Begin the procession →</button>
</div>
<div id="procession" class="procession" hidden aria-live="polite"></div>
<div class="bench-wrap"><ol class="bench">{seats}</ol></div>
<section class="caveat">
  <div class="caveat__inner">
    <h2>Two honest gaps</h2>
    <p><strong>Number 16 is missing.</strong> The scan of Budge's 1904 name list drops the entry
       between 15 and 17. It has not been filled in from memory or from a secondary retelling.
       The gap is recorded as a gap.</p>
    <p><strong>Seventeen declarations are missing.</strong> The 1901 anthology prints only the
       first twenty-five, so seventeen judges here have a name and a seat but no town and no
       sin. Budge's 1895 <em>Papyrus of Ani</em> is the obvious source for the rest.</p>
    <p>The roster is assembled from two works by the same translator, drawn from the same sheet
       of the same papyrus. Where they overlap they agree — and that agreement is checked
       automatically, because during development the check caught a real column-slip that had
       shifted every name from 21 onward by one.</p>
  </div>
</section>
<section class="provenance">
  <div class="provenance__inner">
    <h2>Where this comes from</h2>
    <p>One witness: the <strong>Papyrus of Nebseni</strong>, British Museum No. 9,900,
       <strong>sheet 30</strong>. Both sources below are public domain, both are Budge, and both
       are read from that same sheet.</p>
    <ul>
      <li><strong>Budge 1901</strong>, <em>Egyptian Literature</em> — the <strong>town and the
          sin</strong> for declarations 1–25. He renders most assessors by translating their
          epithets ("thou Crusher of bones") rather than transliterating their names.</li>
      <li><strong>Budge 1904</strong>, <em>The Gods of the Egyptians</em> vol. I — the
          transliterated Egyptian <strong>names</strong> for the full list.</li>
    </ul>
    <p>Merging the two recovers <strong>41 of the 42 names</strong>, and a complete record —
       name, town and sin — for <strong>24</strong>. Numbers 5, 11, 17, 19 and 22 carry
       recognisable names in both and were extracted independently; they match.</p>
    <p class="provenance__caveat">The Budge caveat applies. Both works are used here for
       transcription of names, places and formulae — where he is most dependable — and
       <strong>not for interpretation</strong>.</p>
  </div>
</section>"""
    return shell("The Bench of Forty-Two", body, cls="page-bench", active="/assessors/",
                 path="/assessors/", image="/static/img/gate-bench.jpg")


# ---------------------------------------------------------------- method / audit / index

def render_method(grades):
    badge_rows = "".join(
        f'<tr><td>{badge_pill(b["badge"], dates=False)}</td>'
        f'<td class="num">{html.escape(b["dates"])}</td>'
        f'<td>{html.escape(b["glance"])}</td></tr>'
        for b in _GLOSS.get("badges", [])
    )
    chrono_note = html.escape(_GLOSS.get("chronology_note", ""))
    rows = "".join(
        f'<tr><td>{grade_pill(g)}</td>'
        f'<td>{html.escape(GRADE_GLOSS.get(g, GRADES[g][2]))}</td>'
        f'<td class="num">{grades.get(g, 0)}</td></tr>'
        for g in GRADES
    )
    body = f"""
<section class="pagehead">
  <div class="pagehead__inner">
    <h1>How this reference works</h1>
    <p class="lede">Most online pantheon references present every name with equal confidence.
       That is not possible honestly. Some gods have three thousand years of attestation across
       a dozen corpora. Some are a name in a spell list and nothing else.</p>
  </div>
</section>
<div class="prose-page">
  <h2>Every entry declares a grade</h2>
  <div class="table-scroll"><table><thead><tr><th>Grade</th><th>Meaning</th><th>Count</th></tr></thead>
  <tbody>{rows}</tbody></table></div>
  <p class="rule-callout">A grade rises only when a new attestation is found — <strong>never by
     writing more</strong>. That single rule is what stops a reference like this drifting into
     invention.</p>

  <h2>How to read a period badge</h2>
  <p>A badge dates the earliest evidence established here for the figure or role in question.
     An earlier source may yet come to light. A single dated text gives no guarantee of
     continuous worship in later periods.</p>
  <div class="table-scroll"><table><thead><tr><th>Badge</th><th>Dates</th><th>What it means</th></tr></thead>
  <tbody>{badge_rows}</tbody></table></div>
  <p class="chrono-note">{chrono_note}</p>

  <h2>Attribution claims, not truth claims</h2>
  <p>Egyptian religion is three millennia of local theologies that openly contradict each other.
     The Heliopolitan Ennead and the Hermopolitan Ogdoad are rival creation accounts, both
     orthodox, both current at once. Osiris at Abydos is not Osiris at Busiris. We record what a
     <em>text</em> says, from a place, in a period. The variation is the product, not a problem
     to resolve.</p>

  <h2>The Budge problem</h2>
  <p>In Egyptology, public-domain availability and scholarly reliability run in opposite
     directions. Budge died in 1934, so his work is free and everywhere — and by modern standards
     substantially unreliable. The accurate translations are in copyright.</p>
  <p>So: Budge is used here for <strong>transcribed name lists and reproduced plates</strong>,
     where he is a competent copyist, and never as the sole support for a claim about what a text
     <em>means</em>.</p>

  <h2>Two kinds of content, never mixed</h2>
  <p><strong>The record</strong> is verified loci from dated sources. Citable.
     <strong>Investigated claims</strong> is working material that has not been confirmed —
     shown so an open investigation is visible rather than hidden, and never merged into the
     record. Wherever you see it, it carries a notice saying exactly that.</p>

  <h2>The companion pages</h2>
  <ul>
    <li><a href="/audit/">The provenance audit</a> — the names that could not be traced,
        kept and investigated rather than deleted.</li>
    <li><a href="/sources/">Sources</a> — every work cited, and exactly which claims rest
        on each one.</li>
    <li><a href="/changelog/">Changelog</a> — how the grades have moved over time.</li>
  </ul>

  <h2>How many Egyptian gods are there?</h2>
  <p>There is no single answer, and the spread is the useful part. This census carries 497 names.
     Scholarship can name roughly 1,500 distinct deities. Leitz's lexicon catalogues around
     56,000 — but that is a count of <em>names and epithets</em>, not gods, because a single
     deity accumulates dozens of bynames, some of which later became gods in their own right.</p>
  <p>Sorting those apart is most of the work. It is also why one of our verdicts is
     <em>epithet, not a deity</em>.</p>
</div>"""
    return shell("Method", body, cls="page-method", active="/method/", path="/method/")


def render_audit(verdicts):
    groups = {}
    for v in verdicts["verdicts"]:
        groups.setdefault(v["verdict"], []).append(v)

    titles = {
        "not-a-deity": ("Not a deity", "The name is real, but it belongs to another category."),
        "epithet": ("An epithet", "A byname of a known god, not an independent deity."),
        "plausible-pending-primary": ("Plausible, awaiting a primary source",
                                      "Described as deities by sources we do not accept. No primary attestation found yet."),
        "unsupported-pending": ("Unsupported by any check available",
                                "Nothing found. Recorded as an open gap, not declared a fabrication."),
    }
    blocks = ""
    for key in ["not-a-deity", "epithet", "plausible-pending-primary", "unsupported-pending"]:
        items = groups.get(key, [])
        if not items:
            continue
        t, d = titles[key]
        cards = "".join(f"""
<article class="verdict verdict--{key}">
  <h3><a href="/god/{re.sub(r'[^a-z0-9]+', '-', v['name'].lower()).strip('-')}/">{html.escape(v['name'])}</a></h3>
  <p class="verdict__ev">{md.inline(v['evidence'])}</p>
  <p class="verdict__next"><strong>What would settle it:</strong> {md.inline(v['settles_it'])}</p>
</article>""" for v in items)
        vg = VERDICT_GLOSS.get(key, {})
        plain = (f'<p class="verdict-group__plain">{html.escape(vg["plain"])}</p>'
                 if vg.get("plain") else "")
        blocks += (f'<section class="verdict-group"><h2>{t}</h2>{plain}'
                   f'<p class="lede">{d}</p>'
                   f'<div class="verdict-grid">{cards}</div></section>')

    body = f"""
<section class="pagehead">
  <div class="pagehead__inner">
    <h1>The Provenance Audit</h1>
    <p class="lede">Seventeen names arrived in this corpus from an aggregate list whose only
       citation for them was a source we do not accept — a content farm, a personal website, in
       one case a student project.</p>
    <p class="lede">Deleting them would have been tidier and less useful. A reader who meets one
       of these names elsewhere deserves to find out exactly what it rests on. So we kept them,
       investigated each one, and wrote down the result.</p>
    <p class="lede"><strong>Three of the source list's own links turned out to point at entirely
       unrelated articles</strong> — one to a letter pair, one to an academic degree, one to
       Islamic prayer. Those names had no supporting article at all.</p>
  </div>
</section>
<div class="audit-body">{blocks}</div>
<section class="caveat">
  <div class="caveat__inner">
    <h2>How much weight these verdicts carry</h2>
    <p>Our archived source texts are all Budge-era, so absence from them is <em>weak</em>
       evidence for a modern spelling — the same god may be written quite differently there. We
       search on consonantal skeletons to compensate, because Egyptian was written without
       vowels, but the method is coarse.</p>
    <p><strong>"Unsupported" means "no support found by these checks."</strong> It does not mean
       proven fabricated, and no entry here says otherwise.</p>
  </div>
</section>"""
    return shell("Provenance Audit", body, cls="page-audit", active="/audit/",
                 path="/audit/", image="/static/img/gate-audit.jpg")


def render_index(entries):
    by_letter = {}
    for e in entries:
        k = e["display_name"][:1].upper()
        by_letter.setdefault(k if k.isalpha() else "#", []).append(e)

    jump = "".join(f'<a href="#l-{k}">{k}</a>' for k in sorted(by_letter))
    blocks = ""
    for k in sorted(by_letter):
        items = "".join(f"""
<li class="idx__item idx__item--{e.get('grade','stub')}" data-grade="{e.get('grade','stub')}">
  <a href="/god/{e['slug']}/">
    <span class="idx__name">{html.escape(e['display_name'])}</span>
    {f'<span class="idx__epi">{html.escape(e["epithet"])}</span>' if e.get('epithet') else ''}
  </a>
  {grade_pill(e.get('grade'))}
</li>""" for e in sorted(by_letter[k], key=lambda x: x["display_name"].lower()))
        blocks += f'<section class="idx__group" id="l-{k}"><h2>{k}</h2><ul class="idx__list">{items}</ul></section>'

    body = f"""
<section class="pagehead">
  <div class="pagehead__inner">
    <h1>All entries</h1>
    <p class="lede">{len(entries)} records, including alternate spellings.
       Stubs are unverified and should not be cited.</p>
    <nav class="jump">{jump}</nav>
    <div class="filter" role="group" aria-label="Filter by research grade">
      <span class="filter__label">Show</span>
      <button class="filter__btn is-on" data-grade="all">All {len(entries)}</button>
      <button class="filter__btn" data-grade="researched">Hide stubs</button>
      <button class="filter__btn" data-grade="full">● full</button>
      <button class="filter__btn" data-grade="partial">◐ partial</button>
      <button class="filter__btn" data-grade="name-only">○ name-only</button>
      <button class="filter__btn" data-grade="audit">⚠ audit</button>
      <button class="filter__btn" data-grade="stub">☐ stub</button>
      <button class="filter__btn" data-grade="duplicate">⇄ duplicate</button>
    </div>
    <p class="filter__count" id="filter-count" aria-live="polite"></p>
  </div>
</section>
<div class="idx">{blocks}</div>"""
    return shell("All entries", body, cls="page-index", active="/gods/", path="/gods/")


def source_index(entries):
    """Invert the corpus: citation key -> everything that rests on it.

    This is the audit page's logic applied to sources instead of names. A reader
    who distrusts a source — and the Budge caveat invites exactly that — can see
    precisely which claims would fall over with it.
    """
    idx = {}
    for e in entries:
        for a in e.get("attestations", []):
            key = a["source"].strip("[]`")
            rec = idx.setdefault(key, {"key": key, "rows": [], "entries": set(), "note": ""})
            rec["rows"].append((e, a))
            rec["entries"].add(e["slug"])
        # the Sources bullets carry the full bibliographic line; keep the longest
        for line in e.get("sources", []):
            m = re.match(r"^`?\[?([a-z0-9-]+)\]?`?\s*[—–-]\s*(.+)$", line.strip())
            if m and m.group(1) in idx:
                note = m.group(2)
                # Source lines are apparatus and cross-reference internal files
                # ("see the Budge caveat in `04-BIBLIOGRAPHY.md`"). Those must not
                # surface in display prose — 06-EDITORIAL-STANDARD.md rule 2.
                note = re.sub(r"\s*\(?\s*`?[\w-]+\.md`?\s*\)?", "", note)
                note = re.sub(r"\s{2,}", " ", note).strip(" ;,")
                if len(note) > len(idx[m.group(1)]["note"]):
                    idx[m.group(1)]["note"] = note
    return idx


def render_source(rec, total_entries):
    key = rec["key"]
    rows = sorted(rec["rows"], key=lambda r: r[0]["display_name"])
    n_entries, n_rows = len(rec["entries"]), len(rows)
    share = n_rows / max(total_entries, 1)

    trs = "".join(
        f'<tr><td><a href="/god/{e["slug"]}/">{html.escape(e["display_name"])}</a> '
        f'{grade_pill(e.get("grade"))}</td>'
        f'<td>{html.escape(a["locus"])}</td><td>{html.escape(a["attests"])}</td></tr>'
        for e, a in rows
    )

    budge = "budge" in key
    caveat = ""
    if budge:
        caveat = """
<div class="banner banner--brief"><strong>The Budge caveat applies.</strong>
Budge died in 1934, so his work is public domain and everywhere — and by modern
Egyptological standards substantially unreliable. This reference uses him for
<em>transcribed name lists and reproduced plates</em>, where he is a competent
copyist, and never as the sole support for a claim about what a text
<em>means</em>. Judge the rows below on that basis.</div>"""

    body = f"""
<section class="pagehead">
  <div class="pagehead__inner">
    <p class="eyebrow">Source</p>
    <h1><code class="srckey">{html.escape(key)}</code></h1>
    <p class="lede">{md.inline(rec["note"]) if rec["note"] else "No bibliographic line recorded yet."}</p>
    <p class="lede"><strong>{n_rows}</strong> attestation{"s" if n_rows != 1 else ""}
       across <strong>{n_entries}</strong> entr{"ies" if n_entries != 1 else "y"} rest on this
       source — {share:.0%} of every attestation in the corpus.</p>
  </div>
</section>
<div class="prose-page prose-page--wide">
  {caveat}
  <h2>What rests on it</h2>
  <p class="record__intro">If this source were withdrawn, these are the claims that
     would need re-sourcing. That is the point of listing them.</p>
  <div class="table-scroll"><table class="record__table">
    <thead><tr><th>Entry</th><th>Locus</th><th>Attests</th></tr></thead>
    <tbody>{trs}</tbody>
  </table></div>
  <p><a class="more" href="/sources/">← All sources</a></p>
</div>"""
    return shell(f"Source: {key}", body, cls="page-source", active="/sources/",
                 path=f"/source/{key}/",
                 desc=f"{n_rows} attestations in the Egyptian God Corpus rest on {key}.")


def render_sources(entries):
    idx = source_index(entries)
    total = sum(len(r["rows"]) for r in idx.values())

    def card_note(note):
        # The whole card links to a source. Keep the external links on that
        # detail page and in the bibliography, outside this anchor.
        return md.inline(md.LINK.sub(lambda m: m.group(1), note)) if note else "—"

    cards = "".join(f"""
<a class="srccard" href="/source/{r['key']}/">
  <code class="srckey">{html.escape(r['key'])}</code>
  <p class="srccard__note">{card_note(r['note'])}</p>
  <p class="srccard__count"><strong>{len(r['rows'])}</strong> attestations ·
     {len(r['entries'])} entries</p>
  <div class="srcbar"><span style="width:{len(r['rows']) / max(total,1):.1%}"></span></div>
</a>""" for r in sorted(idx.values(), key=lambda x: -len(x["rows"])))

    seen = {}
    for e in entries:
        for s in e.get("sources", []):
            key = re.sub(r"\s+", " ", s)
            seen.setdefault(key, 0)
            seen[key] += 1
    items = "".join(f"<li>{md.inline(s)}</li>" for s in sorted(seen))
    body = f"""
<section class="pagehead">
  <div class="pagehead__inner">
    <h1>Sources</h1>
    <p class="lede">Every source cited anywhere in the corpus. Public-domain works are archived
       locally and can be re-checked; works in copyright are cited and never reproduced.</p>
    <p class="lede"><strong>Follow any key to see exactly what rests on it.</strong> If a source
       turned out to be wrong, these pages tell you which claims would have to go with it —
       which is the only honest way to publish a reference built on century-old translations.</p>
  </div>
</section>
<div class="srcgrid-wrap">
  <h2 class="srcgrid__h">Load-bearing sources</h2>
  <div class="srcgrid">{cards}</div>
</div>
<div class="prose-page">
  <h2>Full bibliographic lines</h2>
  <ul class="sourcelist">{items}</ul>
</div>"""
    return shell("Sources", body, cls="page-sources", active="/sources/", path="/sources/")


def render_plates():
    """The historical track, gathered. Genuine period images, each with its
    source — the counterweight to the generated art everywhere else."""
    plates = [pl for pl in _PLATES.get("plates", [])
              if (STATIC / "img" / pl["file"]).exists()]

    # A plate's slug is usually an entry, but pages want plates too — /harper/ claims the
    # tomb-harpist relief. Routing every slug to /god/<slug>/ produced two broken links the
    # moment a page slug appeared (C410). Resolve against DOC_PAGES first, entry second.
    def plate_href(slug):
        if slug in DOC_PAGES:
            return DOC_PAGES[slug][0]
        return f"/god/{slug}/"

    def plate_label(slug):
        if slug in DOC_PAGES:
            return DOC_PAGES[slug][1]
        return slug.replace("-", " ").title()

    cards = ""
    for pl in sorted(plates, key=lambda x: x["slug"]):
        src = (f'<a href="{html.escape(pl["commons_page"])}" rel="noopener">Wikimedia Commons</a>'
               if pl.get("commons_page") else "—")
        artist = html.escape(pl["artist"])[:120] if pl.get("artist") else ""
        when = html.escape(pl["date"])[:60] if pl.get("date") else ""
        cards += f"""
<figure class="plate">
  <a href="{plate_href(pl['slug'])}" class="plate__link">
    {asset(pl.get("thumb", pl["file"]), pl["caption"], "plate__img", "plate")}
  </a>
  <figcaption class="plate__cap">
    <p class="plate__caption">{html.escape(pl["caption"])}</p>
    <p class="plate__meta">
      <a href="{plate_href(pl['slug'])}">{html.escape(plate_label(pl['slug']))}</a>
      · {html.escape(pl["licence"])}
      {f'· {when}' if when else ''}
    </p>
    <p class="plate__src">{src}{f' · {artist}' if artist else ''}</p>
  </figcaption>
</figure>"""

    body = f"""
<section class="pagehead">
  <div class="pagehead__inner">
    <h1>The Plates</h1>
    <p class="lede">Genuine period images — papyri, statues, temple photographs — gathered in
       one place. Every one is public domain, and every one names its source.</p>
    <p class="lede"><strong>This is deliberately not a gallery of our own artwork.</strong>
       This reference draws new pictures for entries where the attested iconography supports
       it, and labels them plainly as new. These are the other track: things that actually
       survive from the ancient world, or photographs of them.</p>
    <p class="lede">{len(plates)} plates so far. The collection grows as entries are
       researched — an entry earns a plate when someone finds the right one and can say
       where it came from.</p>
  </div>
</section>
<div class="plategrid">{cards}</div>
<section class="caveat">
  <div class="caveat__inner">
    <h2>How these were chosen</h2>
    <p>Sourced from Wikimedia Commons by <code>scripts/fetch-plates.py</code>, which
       <strong>refuses to download anything Commons does not report as public domain</strong>.
       A plate whose rights are unclear is worse than no plate: this reference exists to be
       checkable, and that has to include its pictures.</p>
    <p>Captions describe what the image shows. Where a plate is a modern photograph of an
       ancient object, the object is ancient and the photograph is the licensed work — the
       licence shown is the photograph's.</p>
  </div>
</section>"""
    return shell("The Plates", body, cls="page-plates", active="/plates/", path="/plates/",
                 desc="Public-domain historical plates of Egyptian gods, each with its source.")


def render_404():
    """A reader who lands here was looking for a specific name. Give them the
    search box, not an apology."""
    body = """
<section class="pagehead">
  <div class="pagehead__inner">
    <p class="eyebrow">404</p>
    <h1>That page isn't here</h1>
    <p class="lede">Try another spelling, or browse the alphabetical list of entries.</p>
    <form class="search" role="search" onsubmit="return false">
      <label class="visually-hidden" for="q">Search the corpus</label>
      <input id="q" type="search" autocomplete="off" placeholder="Search any name — Osiris, Auset, wsjr…">
      <div id="results" class="search__results" hidden></div>
    </form>
    <p class="hero__hint">Every spelling is indexed. Type <em>Auset</em> and you will land on Isis.</p>
  </div>
</section>
<div class="prose-page">
  <h2>Or start somewhere</h2>
  <ul>
    <li><a href="/gods/">All entries</a>, filterable by how well researched they are</li>
    <li><a href="/hours/">The Twelve Hours</a> — the sun's night journey</li>
    <li><a href="/assessors/">The Bench of Forty-Two</a> — the judges of the dead</li>
    <li><a href="/plates/">The Plates</a> — public-domain historical images</li>
    <li><a href="/method/">Method</a> — how this reference works, and what its grades mean</li>
  </ul>
</div>"""
    return shell("Not found", body, cls="page-404", path="/404.html", search=False)


def render_changelog():
    """Grades over time. A grade only rises when new evidence is found, so this
    is a record of the corpus getting more honest rather than merely bigger."""
    hist = load("grade-history.json") or {"snapshots": []}
    snaps = hist["snapshots"]

    rows = ""
    for i, snap in enumerate(reversed(snaps)):
        g = snap["grades"]
        prev = snaps[len(snaps) - i - 2]["grades"] if i < len(snaps) - 1 else None
        cells = ""
        for key in GRADES:
            now = g.get(key, 0)
            delta = ""
            if prev is not None:
                d = now - prev.get(key, 0)
                if d:
                    delta = f'<span class="delta delta--{"up" if d > 0 else "down"}">{d:+d}</span>'
            cells += f'<td class="num">{now}{delta}</td>'
        note = html.escape(snap.get("note", ""))
        rows += (f'<tr><td>{snap["date"]}</td>{cells}'
                 f'<td class="num">{snap.get("total", "")}</td><td>{note}</td></tr>')

    empty = ('<p class="lede">No snapshots recorded yet. Run '
             '<code>python3 scripts/track-grades.py</code> after a research pass.</p>')

    body = f"""
<section class="pagehead">
  <div class="pagehead__inner">
    <h1>Changelog</h1>
    <p class="lede">A grade in this corpus rises only when a new attestation is found — never
       by writing more prose. So this table is not a record of the reference getting
       <em>bigger</em>. It is a record of it getting <strong>better evidenced</strong>.</p>
    <p class="lede">Each total includes alternate spellings. A stub may have been searched
       without yielding a confirmed identification.</p>
  </div>
</section>
<div class="prose-page prose-page--wide">
  {'<div class="table-scroll"><table><thead><tr><th>Date</th><th>● full</th><th>◐ partial</th>'
   '<th>○ name-only</th><th>⚠ audit</th><th>☐ stub</th><th>⇄ duplicate</th><th>Total</th><th>Note</th></tr></thead>'
   f'<tbody>{rows}</tbody></table></div>' if rows else empty}
</div>"""
    return shell("Changelog", body, cls="page-changelog", path="/changelog/")


# ---------------------------------------------------------------- main

def build_lock():
    """Refuse to run while another build is in progress.

    Concurrent builds have corrupted dist/ before: several processes wrote the
    same paths at once and the enclosing iCloud-synced folder responded by
    creating "index 5.html" conflict copies, leaving a half-built site. One
    build at a time.
    """
    lock = SITE / ".build.lock"
    if lock.exists():
        try:
            pid = int(lock.read_text().strip())
            os.kill(pid, 0)          # signal 0 = "does this process exist?"
        except (ValueError, ProcessLookupError, PermissionError):
            lock.unlink(missing_ok=True)   # stale lock from a killed build
        else:
            sys.exit(f"another build is running (pid {pid}). "
                     f"If that is wrong, delete {lock}")
    lock.write_text(str(os.getpid()))
    return lock


def sweep_conflict_copies():
    """Remove 'index 5.html'-style duplicates left by a sync client."""
    strays = list(DIST.rglob("* [0-9]*"))
    for p in strays:
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        else:
            p.unlink(missing_ok=True)
    return len(strays)



def warn_if_stale():
    """entries.json is derived from entries/*.md and nothing rebuilds it automatically.

    This has now caused two confusing sessions: lint-retellings.py reported entries as
    ungraded stubs that had just been written, and build.py silently emitted a stale page
    with a link the source file no longer contained. Both looked like logic bugs and were
    just an unrun build step.
    """
    import sys
    root = Path(__file__).resolve().parent
    root = root if (root / "entries").is_dir() else root.parent
    data = root / "data" / "entries.json"
    if not data.exists():
        return
    newest = max((p.stat().st_mtime for p in (root / "entries").glob("*.md")), default=0)
    if newest > data.stat().st_mtime:
        print("  ! data/entries.json is older than entries/*.md — "
              "run scripts/build-json.py first", file=sys.stderr)


def main():
    warn_if_stale()
    lock = build_lock()
    # Clear the contents rather than the directory itself: a running preview
    # server (or a watching editor) holds dist/ open, and rmtree on the root
    # then fails with "Directory not empty".
    DIST.mkdir(parents=True, exist_ok=True)

    payload = load("entries.json")
    entries = payload["entries"]
    grades = payload["grades"]
    ENTRY_SLUGS.update(e["slug"] for e in entries)

    resolve_variants(entries)

    # Invert the Related graph once, so every entry can show "linked from".
    by_slug = {e["slug"]: e for e in entries}
    for e in entries:
        for r in e.get("related", []):
            target = re.sub(r"[^a-z0-9]+", "-", r.lower()).strip("-")
            if target in by_slug and target != e["slug"]:
                BACKLINKS.setdefault(target, []).append((e["slug"], e["display_name"]))

    for src in STATIC.rglob("*"):
        if src.is_dir():
            continue
        dst = DIST / "static" / src.relative_to(STATIC)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists() or dst.stat().st_size != src.stat().st_size:
            shutil.copy2(src, dst)


    write([], render_home(entries, grades))
    write(["gods"], render_index(entries))
    write(["method"], render_method(grades))
    write(["sources"], render_sources(entries))

    src_idx = source_index(entries)
    for rec in src_idx.values():
        write(["source", rec["key"]], render_source(rec, sum(len(r["rows"]) for r in src_idx.values())))

    write(["changelog"], render_changelog())
    write(["plates"], render_plates())
    (DIST / "404.html").write_text(render_404())

    amduat = load("amduat-hours.json")
    if amduat:
        write(["hours"], render_hours(amduat, load("book-of-gates.json")))
    merged = load("assessors-merged.json")
    if merged:
        write(["assessors"], render_assessors(merged))
    verdicts = load("audit-verdicts.json")
    if verdicts:
        write(["audit"], render_audit(verdicts))

    for slug, (route, _title, _cls) in DOC_PAGES.items():
        html_doc = render_doc_page(slug)
        if html_doc:
            write([route.strip("/")], html_doc)

    for e in entries:
        write(["god", e["slug"]], render_entry(e))

    # search index — display name, headword, and every variant (SITE-SPEC §5)
    idx = [{
        "s": e["slug"],
        "n": e["display_name"],
        "e": e.get("epithet", ""),
        "g": e.get("grade", "stub"),
        "v": " ".join([e.get("headword", "")] + e.get("also_known_as", [])),
    } for e in entries]
    (DIST / "search-index.json").write_text(json.dumps(idx, ensure_ascii=False, separators=(",", ":")))

    # ---- sitemap + robots.
    #
    # The URL list used to be assembled by hand: every entry, every source, and a
    # literal set of eight doc routes. Doc pages have been added steadily since, and
    # nothing updated that literal — so 35 pages were missing from the sitemap,
    # including every thematic page the site was built to be read for: the Epithet
    # Trap, the Names of Osiris, the Harper, all twelve divisions. They would have
    # been invisible to search engines on launch day (C455).
    #
    # Deriving the list from the files actually written removes the parallel list that
    # drifted. The sitemap is now a description of the build rather than a second
    # opinion about it, and cannot fall behind again.
    urls = sorted(
        "/" + str(p.parent.relative_to(DIST)).replace(".", "").lstrip("/") + "/"
        for p in DIST.rglob("index.html")
    )
    # Variant pages stay reachable for readers. Their canonical URL is the
    # main entry, which already has its own sitemap record.
    aliases = {f"/god/{slug}/" for slug in VARIANT_OF}
    urls = sorted({u.replace("//", "/") for u in urls} - aliases)
    today = date.today().isoformat()

    # A sitemap needs absolute URLs; the spec requires them and Google rejects the file
    # without them. With BASE_URL unset every <loc> came out as "/god/isis/", which is
    # not a URL. Writing an invalid sitemap is worse than writing none, so pre-launch
    # builds now skip it and say so.
    # lastmod is read back out of each page's structured data rather than set
    # to the build date. Telling a crawler that all 675 URLs changed today,
    # every time the site is rebuilt, is both untrue and — after it has been
    # untrue a few times — ignored. Entries carry their real drafting date;
    # the index and thematic pages, which genuinely are regenerated each
    # build, keep the build date.
    def lastmod(url_path):
        page = DIST / url_path.strip("/") / "index.html"
        try:
            found = re.search(r'"dateModified":"(\d{4}-\d{2}-\d{2})"',
                              page.read_text(encoding="utf-8"))
        except OSError:
            return today
        return found.group(1) if found else today

    if BASE_URL:
        entries_xml = "".join(
            f"  <url><loc>{BASE_URL}{u}</loc><lastmod>{lastmod(u)}</lastmod></url>\n"
            for u in urls)
        (DIST / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{entries_xml}</urlset>\n")
    else:
        (DIST / "sitemap.xml").unlink(missing_ok=True)
        print(f"  no sitemap written — BASE_URL is unset, so all {len(urls)} <loc> "
              "values would be relative and the file would be invalid.")

    if NOINDEX:
        robots = ("# Pre-launch: the whole site is withheld from indexing.\n"
                  "# Set NOINDEX = False in site/build.py to open it up.\n"
                  "User-agent: *\nDisallow: /\n")
    else:
        robots = ("User-agent: *\nAllow: /\n\n"
                  + (f"Sitemap: {BASE_URL}/sitemap.xml\n" if BASE_URL else ""))
    (DIST / "robots.txt").write_text(robots)

    strays = sweep_conflict_copies()
    lock.unlink(missing_ok=True)

    pages = len(list(DIST.rglob("index.html")))
    print(f"built {pages} pages -> {DIST.relative_to(ROOT)} "
          f"({WRITE_STATS['written']} written, {WRITE_STATS['unchanged']} unchanged)")
    if strays:
        print(f"  swept {strays} sync-conflict duplicate(s) from dist/")
    print(f"  entries {len(entries)} | grades " +
          " ".join(f"{k}:{v}" for k, v in sorted(grades.items())))
    wanted = ["mark-feather.svg", "hero-horizon.jpg", "gate-hours.jpg",
              "gate-bench.jpg", "gate-audit.jpg", "bench-hall.jpg"]
    for e in entries:
        if not hold_reason(e):
            wanted += [f"card-{e['slug']}.jpg", f"art-{e['slug']}.jpg"]
    missing = [n for n in wanted if not (STATIC / "img" / n).exists()]
    if missing:
        print(f"  missing commissioned art files: {len(missing)} of {len(wanted)}"
              f" — run scripts/check-assets.py for expected files")
    print(f"  source pages {len(src_idx)} | backlinks on {len(BACKLINKS)} entries")
    if NOINDEX:
        print("  NOINDEX is ON — the site is withheld from search engines. "
              "Set NOINDEX = False in site/build.py to launch.")
    if not BASE_URL:
        print("  BASE_URL is unset — sitemap and OpenGraph URLs are relative. "
              "Set it once the domain is decided.")


if __name__ == "__main__":
    main()
