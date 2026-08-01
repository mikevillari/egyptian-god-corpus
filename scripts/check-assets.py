#!/usr/bin/env python3
"""Verify the art that landed in site/static/img/.

Run this after dropping a batch from Codex. It reports, per expected slot:
present / missing, and whether the delivered pixel dimensions match the spec.
It also flags files in the folder that the site will never load — usually a
typo'd or renamed filename, which otherwise fails silently as a placeholder.

Dimensions are read straight from the file headers, so there is no dependency
on Pillow.

    python3 scripts/check-assets.py
"""
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "site" / "static" / "img"

GLOBAL_SLOTS = {
    # Linked from every page's <head> in build.py. It was absent from this list and so
    # reported as an unrecognised file on every run — a false flag on a required asset.
    "favicon.svg": None,          # square, but the source is hand-authored; don't police it
    "mark-feather.svg": (64, 64),
    "hero-horizon.jpg": (2400, 1030),
    "gate-hours.jpg": (1200, 900),
    "gate-bench.jpg": (1200, 900),
    "gate-audit.jpg": (1200, 900),
    "bench-hall.jpg": (2400, 686),
}
PER_GOD = {"card-{}.jpg": (800, 800), "art-{}.jpg": (900, 1200)}
OPTIONAL = {"plate-{}.jpg": (900, 1200)}   # historical plates, sourced separately
HOUR_SLOTS = {f"hour-{h:02d}.jpg": (2400, 900) for h in range(1, 13)}


def png_size(fh):
    fh.seek(16)
    return struct.unpack(">II", fh.read(8))


def jpeg_size(fh):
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
        if marker[0] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                         0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            fh.read(3)
            h, w = struct.unpack(">HH", fh.read(4))
            return w, h
        seg = fh.read(2)
        if len(seg) < 2:
            return None
        fh.seek(struct.unpack(">H", seg)[0] - 2, 1)


def svg_size(path):
    head = path.read_text(errors="ignore")[:800]
    w = re.search(r'width="(\d+)', head)
    h = re.search(r'height="(\d+)', head)
    if w and h:
        return int(w.group(1)), int(h.group(1))
    vb = re.search(r'viewBox="[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)"', head)
    return (int(float(vb.group(1))), int(float(vb.group(2)))) if vb else None


def dimensions(path):
    try:
        if path.suffix == ".svg":
            return svg_size(path)
        with path.open("rb") as fh:
            sig = fh.read(2)
            fh.seek(0)
            if sig == b"\x89P":
                return png_size(fh)
            if sig == b"\xff\xd8":
                return jpeg_size(fh)
    except Exception:
        return None
    return None


# Grade says a god is well enough attested to have an entry. It does NOT say the god has
# an attested APPEARANCE, and 47 of them do not — `mandulis` has two temples and no image,
# `baal` a cult and no image. Their entries say so in `## Art notes` under `New art:`, and
# CODEX-ASSET-PROMPT.md holds those slots rather than asking Codex to invent a face (C442).
# Expecting art for them here would park 47 files in STILL MISSING forever and bury the
# ones that are genuinely outstanding. Same rule, same source of truth, both directions.
REFUSES = re.compile(r"^\**\s*(hold|none|not recommended|not yet|no\b)", re.I)


def drawable(entry):
    """Must stay identical to the held-slot rule in make-asset-prompt.py.

    If the two drift, a god is held out of the brief (so no art is ever commissioned)
    while still being expected here — and sits in STILL MISSING forever, which is how a
    permanent false backlog gets built. Both conditions matter: an entry can carry a
    drawable-sounding art note and still have no iconography line to transcribe.
    """
    slug = entry["slug"]
    icon = re.sub(r"\*", "", entry.get("iconography", "")).strip()
    if not icon or re.match(r"not (described|stated|recorded)", icon, re.I):
        return False
    f = ROOT / "entries" / f"{slug}.md"
    if not f.exists():
        return True
    m = re.search(r"##\s*Art notes(.*)$", f.read_text(), re.S)
    if not m:
        return True
    na = re.search(r"New art:\s*(.+?)(?:\n- |\n##|\Z)", m.group(1), re.S)
    if not na:
        return True
    return not REFUSES.match(re.sub(r"\s+", " ", na.group(1)).strip())


# The failure modes that actually arrive from an image generator: a .jpeg extension, a
# capitalised slug, underscores for hyphens, and a duplicate marker the tool appended
# itself. Normalising all four lets a stray file be matched to the slot it was meant for,
# so the report can name the rename instead of printing two lists to compare by eye.
def norm(name):
    stem, _, ext = name.rpartition(".")
    stem = (stem or name).lower().replace("_", "-").replace(" ", "-")
    stem = re.sub(r"[-\s]*(\(\d+\)|copy|final|v\d+)$", "", stem)   # "art-isis (1)", "-copy"
    stem = re.sub(r"-\d+$", "", stem)                              # "art-isis-1"
    ext = {"jpeg": "jpg", "JPG": "jpg"}.get(ext, ext.lower())
    return f"{stem}.{ext}"


def main():
    entries = json.loads((ROOT / "data" / "entries.json").read_text())["entries"]
    cand = [e for e in entries if e.get("grade") in ("full", "partial")]
    slugs = [e["slug"] for e in cand if drawable(e)]
    held = len(cand) - len(slugs)

    expected = dict(GLOBAL_SLOTS)
    expected.update(HOUR_SLOTS)
    for s in slugs:
        for pattern, size in PER_GOD.items():
            expected[pattern.format(s)] = size
    # Historical plates are sourced, not commissioned, so their filenames and
    # extensions come from the manifest rather than a fixed pattern.
    optional = {p.format(s): sz for s in slugs for p, sz in OPTIONAL.items()}
    plates_file = ROOT / "data" / "plates.json"
    if plates_file.exists():
        for pl in json.loads(plates_file.read_text()).get("plates", []):
            optional[pl["file"]] = None      # dimensions vary by source; don't police them
            if pl.get("thumb"):
                optional[pl["thumb"]] = None

    IMG.mkdir(parents=True, exist_ok=True)
    on_disk = {p.name for p in IMG.iterdir() if p.is_file() and not p.name.startswith(".")}

    present, missing, wrong = [], [], []
    for name, want in sorted(expected.items()):
        if name not in on_disk:
            missing.append(name)
            continue
        got = dimensions(IMG / name)
        if got and want and got != want:
            wrong.append((name, want, got))
        else:
            present.append(name)

    extra = sorted(on_disk - set(expected) - set(optional))
    opt_present = sorted(on_disk & set(optional))

    print(f"expected slots : {len(expected)}")
    print(f"  present      : {len(present)}")
    print(f"  wrong size   : {len(wrong)}")
    print(f"  missing      : {len(missing)}")
    if opt_present:
        print(f"  historical plates present: {len(opt_present)} (sourced, see data/plates.json)")

    # Pair each stray file with the slot it was probably meant for, so an upload that
    # came back as art-Heptet.jpeg is a one-line rename rather than a hunt across two
    # lists 184 entries long.
    by_norm = {norm(m): m for m in missing}
    renames = [(x, by_norm[norm(x)]) for x in extra if norm(x) in by_norm]
    orphans = [x for x in extra if norm(x) not in by_norm]
    claimed = {want for _, want in renames}

    if wrong:
        print("\nWRONG DIMENSIONS — the layout expects these exactly:")
        for name, want, got in wrong:
            print(f"  {name:26s} want {want[0]}×{want[1]}, got {got[0]}×{got[1]}")

    if renames:
        print(f"\nMISNAMED ({len(renames)}) — right image, wrong filename. "
              f"Run this from the project root:\n")
        for got, want in renames:
            print(f"  mv 'site/static/img/{got}' 'site/static/img/{want}'")
        print("\n  Each of these matched a missing slot once case, extension, separators")
        print("  and any duplicate marker were normalised. Check one before running all.")

    if orphans:
        print("\nUNRECOGNISED FILES — the site will never load these, and they do not "
              "resemble any missing slot:")
        for name in orphans:
            print(f"  {name}")
        print("  (note: anything named plate-*.jpg must be a genuine public-domain "
              "engraving, never generated art — see VISUAL-ASSETS.md)")

    still = [m for m in missing if m not in claimed]
    if still:
        print(f"\nSTILL MISSING ({len(still)}):")
        for name in still:
            print(f"  {name}")

    if held:
        print(f"\n{held} slot(s) deliberately held — gods with no attested appearance. "
              "Not counted as missing; see the held table in CODEX-ASSET-PROMPT.md.")

    if not still and not wrong and not extra:
        print("\nAll expected assets present and correctly sized.")


if __name__ == "__main__":
    main()
