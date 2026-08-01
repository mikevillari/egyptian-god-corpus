#!/usr/bin/env python3
"""Triage the remaining stub tier against everything in sources-texts/.

Searching one name at a time stopped paying: five of the last six substantial-tier
names turned out to be absent from the archive entirely. This searches the whole
remaining tier in one pass and sorts it, so the loop knows which names are worth
research time and which need a new source instead.

Writes data/stub-triage.json.

Usage:  python3 scripts/triage-stubs.py [--tier moderate] [--verbose]
"""
import json
import re
from collections import Counter
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "sources-texts"
OUT = ROOT / "data" / "stub-triage.json"   # --tier all
OUT_TIER = ROOT / "data" / "stub-triage-{tier}.json"

TIER = "moderate"
for i, a in enumerate(sys.argv):
    if a == "--tier" and i + 1 < len(sys.argv):
        TIER = sys.argv[i + 1]
VERBOSE = "--verbose" in sys.argv or "-v" in sys.argv

# Budge-era spelling shifts. "Ikhemu-sek" was nearly written off before someone tried
# "Akhemu-seku", so variants are generated rather than hoped for.
SUBS = [
    ("kh", "h"), ("k", "q"), ("q", "k"), ("dj", "tch"), ("j", "tch"),
    ("ch", "tch"), ("w", "u"), ("u", "w"), ("y", "i"), ("i", "y"),
    ("f", "ph"), ("s", "sh"), ("sh", "s"), ("t", "th"), ("e", "a"),
    ("g", "k"), ("b", "p"),
]


# Variants that collide with ordinary English or with common Egyptian words. Generated
# spellings are cheap; a spelling that is also a real word scores high for entirely the
# wrong reason. "Shed" matched "shed a great deal of light", "Bat"->"pat" matched the
# Egyptian *pat* (ancestors), "Satis" matched a hyphenated "satis-faction".
# A generated variant that is an ordinary English word will match hundreds of times for
# entirely the wrong reason. The hand-kept NOISE list below could not keep up once
# trailing-vowel shifts were added: Unta->"Unto", Sait->"Saith", Wai->"Way", Rem->"Ram"
# all reached the top of the findable list. Filter against the system dictionary instead,
# which is exhaustive where a hand list is not.
#
# The deity's own name is never filtered — only generated variants — so a real god who
# happens to share a word (Shed, Bat) is still searched under his own spelling and simply
# has to be read rather than trusted.
def _load_dict():
    for path in ("/usr/share/dict/words", "/usr/dict/words"):
        try:
            return {w.strip().lower() for w in open(path, errors="ignore")
                    if len(w.strip()) > 2}
        except OSError:
            continue
    return set()


ENGLISH = _load_dict()

# One archived source (Mariette 1882) is in French, so French function words and common
# nouns false-positive exactly as English ones did: "sait" scored 24 hits on "on sait
# que", and "men-t" scored 48 on "pavement". The system dictionary is English only.
FRENCH = {
    "sait", "ment", "sont", "dont", "tout", "tous", "peut", "fait", "cela", "meme",
    "meme", "bien", "sans", "sous", "avec", "dans", "pour", "plus", "mais", "leur",
    "elle", "cette", "nous", "vous", "etre", "avoir", "chose", "point", "temps",
    "homme", "terre", "grand", "petit", "nom", "noms", "dieu", "dieux", "roi", "rois",
    "pierre", "salle", "porte", "mur", "murs", "table", "texte", "page", "figure",
    "part", "partie", "place", "trouve", "voir", "note", "date", "serie", "titre",
}


def _wordlike_english(w):
    """True if a generated variant is an ordinary word in either archived language."""
    lw = w.lower()
    if lw in ENGLISH or lw in FRENCH:
        return True
    # web2 carries singulars but not every plural, so "apes" slipped through as a
    # variant of Apesh and matched three drawn apes in a Book of the Dead vignette.
    return lw.endswith("s") and lw[:-1] in ENGLISH

NOISE = {
    "shed", "bat", "pat", "bast", "set", "sat", "satis", "his", "her", "the", "ash",
    "men", "man", "one", "sun", "son", "hat", "hut", "net", "nut", "pet", "put", "tem",
    "ten", "tea", "sea", "see", "sha", "she", "ken", "kek", "heh", "hah", "aha", "eat",
}


# The census snippet is the first line of the Wikipedia article, and for exactly the
# names that matter it lists the alternative transcriptions outright: Wepwawet's reads
# "also rendered Upuaut, Wep-wawet, Wepawet, Apuat, and Ophois". Budge writes him
# **Ap-uat**, which no letter-substitution rule reaches from "Wepwawet" — different
# transcription tradition, not a different spelling. Searching the generated variants
# alone returned 0 hits and would have declared a major jackal god absent from an archive
# that mentions him constantly.
#
# So mine the snippet before trusting any negative.
ALT_PATTERNS = [
    re.compile(r"also (?:rendered|spelled|spelt|written|transliterated|known as)\s+([^.;)]+)", re.I),
    re.compile(r"(?:sometimes|variously) (?:referred to as|called|rendered)\s+([^.;)]+)", re.I),
    re.compile(r"\(\s*(?:Ancient Egyptian|Egyptian)[^)]*?[;:]\s*([^)]+)\)"),
]
# Words that appear inside those clauses but are not names.
ALT_STOP = {"and", "or", "the", "a", "an", "in", "of", "as", "also", "sometimes", "greek",
            "latin", "coptic", "egyptian", "ancient", "hieroglyphic", "coptic:", "coptic,"}


def snippet_alts(snippet):
    """Pull alternative transcriptions out of the census snippet."""
    out = set()
    for rx in ALT_PATTERNS:
        for m in rx.finditer(snippet or ""):
            for piece in re.split(r"[,/]| or | and ", m.group(1)):
                w = piece.strip().strip("\"'\u201c\u201d")
                # keep single tokens and hyphenated ones; drop glosses and phrases
                # Transcriptions of a divine name are capitalised in the article's
                # first line; ordinary prose in the same clause is not. Requiring an
                # initial capital is what separates "Apuat" from "terror".
                if (2 < len(w) < 24 and " " not in w
                        and w[:1].isupper()
                        and w.lower() not in ALT_STOP
                        and re.fullmatch(r"[A-Za-z\u00c0-\u024f'\u2019-]+", w)):
                    out.add(w)
    return out


# Alternate forms the generator cannot reach. It produces vowel-shifts of the modern
# slug, which cannot cross a transliteration tradition (Greek) or a compound boundary
# (Budge's hyphenated theophorics). Heryshaf scored 1 hit while attested in four sources
# under six spellings — Her-shef, Hershef, Hersheft, Heru-shefit, Arsaphes, Harsaphes —
# and a five-name spot check of `absent` verdicts found two outright wrong (C365, C366).
#
# Every pair here is a form actually seen in the archive or a standard Greek rendering.
# Nothing is guessed: if a mapping cannot be pointed at, it does not belong in this table.
ALTERNATES = {
    # Greek ↔ Egyptian
    "heryshaf":     ["Arsaphes", "Harsaphes", "Her-shef", "Hershef", "Hersheft", "Heru-shefit"],
    "imhotep":      ["Imouthes", "I-em-hetep", "Iemhetep"],
    "harpocrates":  ["Heru-pa-khart", "Heru-p-khart", "Harpokrates"],
    "heru-ur":      ["Aroeris", "Haroeris"],
    "taweret":      ["Thoueris", "Ta-urt", "Apet", "Rert"],
    "bastet":       ["Bubastis", "Bast"],
    "wadjet":       ["Uatchit", "Uatchet", "Buto"],
    "anubis":       ["Anpu"],
    "osiris":       ["Asar", "Ausar"],
    "isis":         ["Ast", "Auset"],
    "horus":        ["Heru"],
    "thoth":        ["Tehuti", "Tahuti"],
    "amun":         ["Amen", "Ammon"],
    "sobek":        ["Sebek", "Suchos"],
    "khonsu":       ["Khensu"],
    "nephthys":     ["Nebt-het", "Nebthet"],
    "serqet":       ["Selket", "Serqet", "Selkis"],
    "ihy":          ["Ahi", "Ehi"],
    "shu":          ["Shu"],
    # Budge compounds
    "banebdjedet":  ["Ba-neb-Tettu", "Ba-neb-Tatau", "Baneb-Tettu"],
    "nehebkau":     ["Neheb-ka", "Neheb-kau"],
    "khentiamentiu":["Khent-Amenti", "Khenti-Amentet", "Khent-Amentet"],
    "andjety":      ["Anzti", "Anezti", "Antchti"],
    "shesmu":       ["Shesemu", "Shesmu"],
    "mafdet":       ["Maftet", "Mafdet"],
    "kherty":       ["Kherti"],   # NOT "Khenti" — that is "foremost", 90 hits, a different word

    "heqet":        ["Heket", "Heqet"],
    "renenutet":    ["Rennut", "Renenet", "Thermuthis"],
    "meretseger":   ["Mertseger", "Mert-seger"],
    "nekhbet":      ["Nekheb", "Nekhebet"],
    "montu":        ["Menthu", "Mentu"],
    "sopdet":       ["Sothis", "Septet", "Sept"],
    "sopdu":        ["Sept", "Septu"],
    # "Bakha" VERIFIED 2026-07-30 (C385): "The Egyptian equivalent of the name Bacis,
    # or Bacchis, is Bakha, and this bull is styled the 'living soul of Ra'..."
    # [budge-1904 ii. 352]. Still NOT "Bakhau" — that is the Mountain of the Sunrise,
    # a PLACE. The bull is titled "the bull of the Mountain of the Sunrise (Bakhau),"
    # so the two are related and are not the same word. The C382 removal was correct.
    "buchis":       ["Bakha"],
    # REMOVED — "tchefau" is a class of FOOD ("who stand by your tchefau food"; "thy ka
    # with hu and tchefau foods"), not a god. The mapping was invented from a plausible
    # tch-/dj- correspondence and never checked against a passage. C382.
    # "djefa":      [],
    "wepwawet":     ["Ap-uat", "Apuat", "Upuaut"],
}


def variants(name):
    """Generate plausible Budge-era spellings of a modern headword.

    The headword's own forms are always kept. Derived spellings are dropped when they
    collide with English or with the hand-kept noise list.
    """
    base = name.replace("-", " ").strip()
    keep = {base, base.replace(" ", "-"), base.replace(" ", "")}
    out = set(keep)
    out |= set(ALTERNATES.get(name.lower().replace(" ", "-"), []))
    for a, b in SUBS:
        if a in base.lower():
            out.add(re.sub(a, b, base, flags=re.I))
    # leading vowel shifts: Ikhemu -> Akhemu, Amunet -> Ament
    if base and base[0].lower() in "aeiou":
        for v in "aeiou":
            out.add(v + base[1:])
    # trailing vowel shifts: Babi -> Baba. Budge's transliterations vary most at the
    # end of a word, and this gap cost a real entry — "Babi" returns 1 hit, "Baba"
    # returns 11, including the filiation and the Plutarch identification.
    if len(base) > 3 and base[-1].lower() in "aeiou":
        for v in "aeiou":
            out.add(base[:-1] + v)
        out.add(base[:-1])
    # Short stems generate the most collisions and carry the least signal, so derived
    # variants of a very short name are not worth their false-positive rate.
    if len(base.replace(" ", "")) < 5:
        out = set(keep)
    # Hand-kept alternates are re-added AFTER the short-stem guard. They are attested
    # forms, not generated guesses, so the false-positive reasoning does not apply to
    # them — and applying it anyway kept `ihy` from ever seeing "Ahi" (11 hits).
    out |= set(ALTERNATES.get(name.lower().replace(" ", "-"), []))
    return {v for v in out
            if len(v) >= 3
            and (v in keep
                 or (v.lower() not in NOISE and not _wordlike_english(v)))}


# Words that are everywhere in transliterated Egyptian: "neb" (lord), "neter" (god),
# "heb" (festival), "sah", "ari", "per". Several are also genuine divine names, so they
# cannot simply be dropped — but a hit count for them measures the language, not the
# deity. They get their own verdict so nobody mistakes 235 hits for 235 sightings.
UBIQUITOUS = {
    "neb", "nebt", "nebti", "neter", "neteru", "heb", "sah", "ari", "arit", "per",
    "em", "en", "hra", "ka", "kau", "ba", "bau", "aa", "ur", "urt", "nefer", "maa",
    "sep", "ani", "an", "au", "ta", "tau", "pet", "res", "sekhem", "khu", "akh",
    "ren", "shen", "tem", "user", "hetep", "ankh", "sa", "set", "unt", "uat",
}


def _norm(t):
    """Compare names the way a reader would: case and hyphens are not differences."""
    return (t or "").lower().replace("-", "").replace(" ", "").replace("'", "")


def verdict_for(name, hits, best_term=None, slug=None):
    flat = name.lower().replace("-", "").replace(" ", "")
    # A deity's own name is never filtered out of the search — it has to be searched
    # under its own spelling. But when that spelling is itself an ordinary word, the
    # count measures the language rather than the god, and saying so is more honest
    # than reporting 48 sightings of Men-t that are all "pavement".
    if (flat in UBIQUITOUS or name.lower() in UBIQUITOUS
            or _wordlike_english(flat) or _wordlike_english(name)):
        # Still worth reading — some of these are real gods — but not by score.
        return "common-word"
    # The count is a total across GENERATED variants, so a high score can belong to a
    # word that is not this god at all. Batch 74 found 12 of the top 22 "findable" names
    # scoring on something else: `imentet` took 78 hits from *amentet*, the West;
    # `sebeg` took 41 from *Sebek*, who is Sobek. Reporting those as findable sends the
    # loop off to write an entry out of sightings of a different word entirely (C336).
    #
    # So when the winning term is not the name, say which of two things happened:
    # the term is ordinary vocabulary (the count measures the language), or it is simply
    # a different string (the count measures something, and a human must look).
    if best_term is not None and hits >= 2:
        bt, nm = _norm(best_term), _norm(name)
        known_alts = {_norm(a) for a in ALTERNATES.get((slug or "").lower(), [])}
        if bt != nm and bt != _norm(slug) and bt not in known_alts:
            if bt in UBIQUITOUS or _wordlike_english(bt):
                return "common-word"
            return "collision"
    if hits >= 2:
        return "findable"
    return "marginal" if hits == 1 else "absent"


def main():
    prio = json.loads((ROOT / "data" / "research-priority.json").read_text())
    rows = prio["entries"] if isinstance(prio, dict) else prio

    # Only names that are still stubs are outstanding. Without this the sweep re-searches
    # every name ever written, including the duplicates resolved in batch 35.
    ents = json.loads((ROOT / "data" / "entries.json").read_text())["entries"]
    still_stub = {e["slug"] for e in ents if e.get("grade", "stub") == "stub"}
    if TIER == "all":
        targets = [r for r in rows if r.get("slug") in still_stub]
    else:
        targets = [r for r in rows
                   if r.get("tier", "").startswith(TIER) and r.get("slug") in still_stub]
    if not targets:
        print(f"no entries in tier {TIER!r}")
        return 1

    # Scanning the full text once per term did not scale: 395 names x ~20 variants x 8
    # sources x 2 passes is ~126k regex passes over multi-megabyte strings, and it timed
    # out. Whole-word matching does not need regex at all — index each source's words
    # once, then every lookup is O(1).
    #
    # Two indexes per source. The plain one matches words as written. The de-hyphenated
    # one exists because Budge hyphenates constantly (Ap-uat, Khenti-Amenti,
    # Heru-em-Anpu) and a search for "Apuat" must still find "Ap-uat" — that miss alone
    # had Wepwawet, a major jackal god, recorded as absent from an archive that names him
    # throughout. It also repairs OCR line-break hyphenation for free.
    WORD = re.compile(r"[A-Za-z\u00c0-\u024f']+")
    texts, index, index_flat = {}, {}, {}
    for src in sorted(SOURCES.glob("*.txt")):
        body = re.sub(r"\s+", " ", src.read_text(errors="ignore"))
        texts[src.name] = body
        index[src.name] = Counter(w.lower() for w in WORD.findall(body))
        flat = re.sub(r"(?<=\w)-(?=\w)", "", body)
        index_flat[src.name] = Counter(w.lower() for w in WORD.findall(flat))
    if not texts:
        print("no archived sources")
        return 1

    results = []
    for r in targets:
        name = r.get("display_name") or r["slug"]
        tier_of = r.get("tier", "?").split(" —")[0]
        best_n, best_src, best_term = 0, None, None
        per_term = {}
        alts = snippet_alts(r.get("snippet", ""))
        terms = variants(name) | alts
        for a in list(alts):
            terms |= variants(a)
        for v in sorted(terms):
            n = 0
            key = v.lower()
            flat = key.replace("-", "")
            for fname in index:
                # A hyphenated variant is several words in the plain index, so it can
                # only be found in the flattened one.
                c = index[fname].get(key, 0)
                if not c:
                    c = index_flat[fname].get(flat, 0)
                if c > best_n:
                    best_n, best_src, best_term = c, fname, v
                n += c
            if n:
                per_term[v] = n
        results.append({
            "slug": r["slug"],
            "name": name,
            "tier": tier_of,
            "hits": best_n,
            "best_term": best_term,
            "best_source": best_src,
            "terms_with_hits": per_term or None,
            "snippet_alts": sorted(alts) or None,
            # A single stray hit is usually an index line or a coincidental substring,
            # so the findable threshold is deliberately above 1.
            "verdict": verdict_for(name, best_n, best_term, r.get("slug")),
        })

    results.sort(key=lambda x: -x["hits"])
    payload = {
        "tier": TIER,
        "searched": sorted(index),
        "note": ("Hit counts are the best single variant spelling per name, matched on "
                 "word boundaries, case-insensitive. 'absent' means no archived source "
                 "contains the name under any generated variant \\u2014 it does NOT mean the "
                 "deity is unattested, only that a new source is needed. Always eyeball "
                 "a 'findable' result before trusting it: a common word will score high "
                 "for the wrong reason."),
        "counts": {v: sum(1 for r in results if r["verdict"] == v)
                   for v in ("findable", "marginal", "common-word", "absent")},
        "entries": results,
    }
    out = OUT if TIER == "all" else Path(str(OUT_TIER).format(tier=TIER.replace(" ", "-")))
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")

    c = payload["counts"]
    print(f"triaged {len(results)} {TIER} stubs against {len(texts)} sources")
    print(f"  findable {c['findable']:>3}   marginal {c['marginal']:>3}   "
          f"common-word {c['common-word']:>3}   absent {c['absent']:>3}")
    print(f"  -> {out.relative_to(ROOT)}")
    if VERBOSE:
        for r in results:
            print(f"  {r['verdict']:9} {r['hits']:>4}  {r['name']:<22} {r['best_term'] or ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
