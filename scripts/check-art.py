#!/usr/bin/env python3
"""Report the state of the two art tracks.

Two-track rule: `art-<slug>.jpg` is GENERATED art (Michael, in Codex);
`plate-<slug>.*` is a PUBLIC-DOMAIN historical plate (Claude can source it).
The rule forbids CONFUSING the two tracks — passing a generated image off as a
historical plate, or vice versa. It does NOT forbid a slug from having both: every
"Art notes" section in this corpus specifies a wanted historical plate AND a piece
of new art, so both-tracks-present is the intended finished state, not an error.

A first version of this script reported 28 problems, of which 28 were false
positives: it flagged all 14 both-track slugs as violations, and flagged 14
`*-thumb` files as orphans when they are simply the thumbnails of their plates.
Caught by reconciling against `ls site/static/img/` before trusting the output.
That is C263 recurring in the same form, in a script written for a different
purpose — so the reconciliation step is now permanent, not a one-off.
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "site/static/img"

def slugs(prefix):
    """Map slug -> filename, ignoring `-thumb` derivatives (they are not slots)."""
    out = {}
    for p in IMG.glob(f"{prefix}*"):
        if not p.is_file():
            continue
        stem = p.stem[len(prefix):]
        if stem.endswith("-thumb"):
            continue
        out[stem] = p.name
    return out

art   = slugs("art-")
plate = slugs("plate-")
entries = {p.stem for p in (ROOT / "entries").glob("*.md")}
pages   = {p.stem for p in (ROOT / "pages").glob("*.md")}
targets = entries | pages

both = sorted(set(art) & set(plate))          # fully illustrated — the goal, not a fault
orphan_art   = sorted(set(art)   - targets)
orphan_plate = sorted(set(plate) - targets)
filled = (set(art) | set(plate)) & targets

# "Art notes" sections name what a page or entry still wants.
wants = sorted(s for s in targets
               if s not in art and s not in plate
               and "## Art notes" in (ROOT / ("pages" if s in pages else "entries") / f"{s}.md").read_text())

print(f"generated art-*   {len(art):4d}")
print(f"plates    plate-* {len(plate):4d}")
print(f"targets (entries+pages) {len(targets):4d}")
print(f"both tracks (complete)  {len(both):4d}")
print(f"any art at all    {len(filled):4d}   ({100*len(filled)/len(targets):.1f}%)")
print(f"empty, with Art notes   {len(wants):4d}   <- the plate-pass work queue")

bad = 0
for s in orphan_art:
    print(f"  ORPHAN ART    {art[s]} has no entry or page {s}.md"); bad += 1
for s in orphan_plate:
    print(f"  ORPHAN PLATE  {plate[s]} has no entry or page {s}.md"); bad += 1

if "--wants" in sys.argv:
    print("\nEmpty slots that already specify what they want:")
    for s in wants:
        kind = "page " if s in pages else "entry"
        print(f"  {kind} {s}")

print(f"\n{len(targets)} targets | {bad} problem(s)")
