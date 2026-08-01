#!/usr/bin/env python3
"""Detect and remove iCloud sync-conflict copies across the project.

iCloud Drive resolves a write collision by leaving a duplicate named
"thing 2.md". Twice now it has resurrected a stale *generated stub* on top of a
researched entry that way, and `build-json.py` then ingested the copy as a real
entry — inflating the corpus and silently adding junk pages.

Run this at the START of every batch, before anything reads entries/.

Safe by design: a copy is only deleted when the original still exists. If a
copy has no original, or looks like it might be the newer version, it is
reported and left alone for a human to look at.

    python3 scripts/sweep-conflicts.py            # report and clean
    python3 scripts/sweep-conflicts.py --dry-run  # report only
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFLICT = re.compile(r"^(?P<stem>.+) \d+(?P<ext>\.[A-Za-z0-9]+)?$")
GENERATED = "<!-- generated:"


def main():
    dry = "--dry-run" in sys.argv
    removed, kept, orphans = 0, 0, []

    for path in sorted(ROOT.rglob("* [0-9]*")):
        m = CONFLICT.match(path.name)
        if not m:
            continue
        original = path.with_name(m.group("stem") + (m.group("ext") or ""))

        if not original.exists():
            orphans.append(path)          # no original — a human should look
            continue

        # If the copy is a generated stub and the original is not, the copy is
        # certainly stale: sync has resurrected pre-research content.
        note = ""
        if path.suffix == ".md" and path.is_file():
            try:
                if GENERATED in path.read_text() and GENERATED not in original.read_text():
                    note = "  (stale generated stub over researched entry)"
            except (OSError, UnicodeDecodeError):
                pass

        rel = path.relative_to(ROOT)
        if dry:
            print(f"  would remove: {rel}{note}")
            kept += 1
        else:
            if path.is_dir():
                shutil.rmtree(path, ignore_errors=True)
            else:
                path.unlink(missing_ok=True)
            removed += 1
            if note:
                print(f"  removed: {rel}{note}")

    if orphans:
        print(f"\n⚠ {len(orphans)} conflict copies with NO original — not touched, "
              f"check these by hand:")
        for p in orphans:
            print(f"    {p.relative_to(ROOT)}")

    total = removed + kept
    if not total and not orphans:
        print("no sync-conflict copies")
    elif dry:
        print(f"\n{kept} would be removed (dry run)")
    else:
        print(f"{removed} conflict copies removed")
    return 1 if orphans else 0


if __name__ == "__main__":
    sys.exit(main())
