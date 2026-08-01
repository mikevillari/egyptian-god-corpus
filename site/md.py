"""A minimal Markdown subset renderer.

House convention is no frameworks and no dependencies, so this covers exactly
what the corpus actually uses and nothing more: paragraphs, bold, italic, code
spans, links, blockquotes, bullet lists, and pipe tables.

Link rewriting is the important part — entry files link to each other as
`[isis](isis.md)` and to pages as `../pages/the-twelve-hours.md`, and those have
to become site URLs.
"""
import html
import re

PAGE_ROUTES = {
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
    "the-build-brief": None,          # internal production doc — never published
}

# Entries link to pages by filename, so the link text arrives as a raw slug.
# Give those a readable label instead of printing "the-assessors-of-maat".
PAGE_TITLES = {
    "the-seven-hathors": "the Seven Hathors",
    "the-ninth-division-companies": "the Ninth Division companies",
    "the-gods-of-the-qererts": "the Gods of the Qererts",
    "the-door-of-the-hall-of-two-truths": "the Door of the Hall of Two Truths",
    "the-epithet-trap": "the Epithet Trap",
    "the-metternich-stele": "the Metternich Stele",
    "the-song-of-the-harper": "the Song of the Harper",
    "the-names-of-osiris": "the Names of Osiris",
    "the-names-of-the-hours": "the Names of the Hours",
    "the-first-division": "the First Division",
    "the-second-division": "the Second Division",
    "the-third-division": "the Third Division",
    "the-twelfth-division": "the Twelfth Division",
    "the-fourth-division": "the Fourth Division",
    "the-fifth-division": "the Fifth Division",
    "the-sixth-division": "the Sixth Division",
    "the-seventh-division": "the Seventh Division",
    "the-eighth-division": "the Eighth Division",
    "the-assessors-of-maat": "the Assessors of Maat",
    "the-twelve-hours": "the Twelve Hours",
    "the-ogdoad-of-hermopolis": "the Ogdoad of Hermopolis",
    "the-four-sons-of-horus": "the Four Sons of Horus",
    "the-souls-of-pe-and-nekhen": "the Souls of Pe and Nekhen",
    "the-tenth-division": "the Tenth Division",
    "the-companies-of-the-eleventh-division": "the Companies of the Eleventh Division",
    "the-aai": "the Aai",
    "the-theban-triad": "the Theban Triad",
    "the-triad-of-elephantine": "the Triad of Elephantine",
    "the-rival-creations": "the Rival Creations",
    "the-foreign-gods": "the Foreign Gods",
    "the-domestic-pantheon": "the Domestic Pantheon",
    "maintenance-not-completion": "Maintenance, Not Completion",
    "the-ennead": "the Ennead",
    "the-akhemu-seku": "the Akhemu-seku",
    "the-her-hequi": "the Her-Hequi",
    "the-hours-of-the-day-and-night": "the Hours of the Day and Night",
    "the-twelve-thoueris-goddesses": "the Twelve Thoueris goddesses",
    "the-gate-deities-of-the-underworld": "the Gate Deities of the Underworld",
}

INLINE_CODE = re.compile(r"`([^`]+)`")
BOLD = re.compile(r"\*\*(.+?)\*\*", re.S)
ITALIC = re.compile(r"(?<!\*)\*([^*\n]+?)\*(?!\*)")
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def rewrite_href(href: str):
    """Map a corpus-relative markdown path to a site URL, or None to unlink."""
    href = href.strip()
    if href.startswith(("http://", "https://", "#", "mailto:")):
        return href
    # An href that is already a site-absolute path is a deliberate link to a
    # built route (/audit/, /hours/, /plates/). Leave it alone — the stem logic
    # below would reduce "/audit/" to an empty stem and emit "/god//".
    if href.startswith("/"):
        return href

    stem = href.split("/")[-1]
    if stem.endswith(".md"):
        stem = stem[:-3]

    if "/pages/" in href or stem in PAGE_ROUTES:
        return PAGE_ROUTES.get(stem, None)
    if "data/" in href or re.match(r"^\d\d-", stem) or stem in ("ENTRY-FORMAT", "SITE-SPEC"):
        # Internal apparatus files are not published; keep the text, drop the link.
        return None
    return f"/god/{stem}/"


def inline(text: str) -> str:
    out = html.escape(text, quote=False)

    codes = []

    def stash(m):
        codes.append(m.group(1))
        return f"\x00{len(codes) - 1}\x00"

    out = INLINE_CODE.sub(stash, out)
    out = BOLD.sub(r"<strong>\1</strong>", out)
    out = ITALIC.sub(r"<em>\1</em>", out)

    def link(m):
        label, href = m.group(1), m.group(2)
        url = rewrite_href(href)
        stem = href.split("/")[-1]
        if stem.endswith(".md"):
            stem = stem[:-3]
        if stem in PAGE_TITLES and label.strip() == stem:
            label = PAGE_TITLES[stem]
        return f'<a href="{url}">{label}</a>' if url else label

    out = LINK.sub(link, out)
    out = re.sub(r"\x00(\d+)\x00",
                 lambda m: f"<code>{html.escape(codes[int(m.group(1))])}</code>", out)
    return out


def _table(rows):
    """rows: list of raw '| a | b |' lines. First is header, second is the rule."""
    def cells(line):
        return [c.strip() for c in line.strip().strip("|").split("|")]

    head = cells(rows[0])
    body = [cells(r) for r in rows[2:]] if len(rows) > 2 else []
    out = ['<div class="table-scroll"><table>', "<thead><tr>"]
    out += [f"<th>{inline(c)}</th>" for c in head]
    out.append("</tr></thead><tbody>")
    for r in body:
        out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def render(text: str) -> str:
    if not text:
        return ""
    lines = text.split("\n")
    out, i = [], 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # horizontal rule
        if re.fullmatch(r"-{3,}", stripped):
            out.append("<hr>")
            i += 1
            continue

        # heading inside a section body
        h = re.match(r"^(#{2,4})\s+(.*)$", stripped)
        if h:
            level = min(len(h.group(1)) + 1, 6)
            out.append(f"<h{level}>{inline(h.group(2))}</h{level}>")
            i += 1
            continue

        # table
        if stripped.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            out.append(_table(block))
            continue

        # blockquote
        if stripped.startswith(">"):
            block = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                block.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            inner = render("\n".join(block))
            out.append(f"<blockquote>{inner}</blockquote>")
            continue

        # bullet list
        if re.match(r"^[-*]\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(re.sub(r"^\s*[-*]\s+", "", lines[i]))
                i += 1
            out.append("<ul>" + "".join(f"<li>{inline(t)}</li>" for t in items) + "</ul>")
            continue

        # paragraph — gather until blank or a block starter
        para = []
        while i < len(lines):
            s = lines[i].strip()
            if not s or s.startswith(("|", ">", "#")) or re.match(r"^[-*]\s+", s) \
               or re.fullmatch(r"-{3,}", s):
                break
            para.append(s)
            i += 1
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")

    return "\n".join(out)
