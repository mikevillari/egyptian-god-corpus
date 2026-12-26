#!/usr/bin/env python3
"""Append a dated grade snapshot to data/grade-history.json.

A grade in this corpus rises only when a new attestation is found, never by
writing more prose — so the history of the grade counts is a record of the
reference becoming better *evidenced*, which is the only kind of progress worth
publishing. The site renders this at /changelog/.

Run it after any research pass. It is idempotent per day: re-running on the
same date replaces that day's snapshot rather than stacking duplicates, and it
skips writing entirely if nothing has changed since the last snapshot.

    python3 scripts/track-grades.py                 # snapshot today
    python3 scripts/track-grades.py "note here"     # snapshot with a note
"""
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "grade-history.json"
KEYS = ["full", "partial", "name-only", "audit", "stub", "duplicate"]


def main():
    payload = json.loads((ROOT / "data" / "entries.json").read_text())
    grades = {k: payload["grades"].get(k, 0) for k in KEYS}
    total = payload["count"]
    today = date.today().isoformat()
    note = " ".join(sys.argv[1:]).strip()

    hist = json.loads(OUT.read_text()) if OUT.exists() else {
        "about": ("Grade counts over time. A grade rises only when a new attestation "
                  "is found, never by writing more prose."),
        "snapshots": [],
    }
    snaps = hist["snapshots"]

    # Drop an existing snapshot for today so re-runs replace rather than stack.
    snaps = [s for s in snaps if s["date"] != today]

    if snaps and snaps[-1]["grades"] == grades and not note:
        print(f"no change since {snaps[-1]['date']} — nothing recorded")
        print("  " + "  ".join(f"{k}:{v}" for k, v in grades.items()))
        return

    prev = snaps[-1]["grades"] if snaps else None
    snaps.append({"date": today, "grades": grades, "total": total, "note": note})
    hist["snapshots"] = sorted(snaps, key=lambda s: s["date"])
    OUT.write_text(json.dumps(hist, ensure_ascii=False, indent=2))

    print(f"snapshot {today} -> {OUT.relative_to(ROOT)}  ({len(hist['snapshots'])} total)")
    for k in KEYS:
        delta = ""
        if prev is not None:
            d = grades[k] - prev.get(k, 0)
            if d:
                delta = f"  ({d:+d})"
        print(f"  {k:10s} {grades[k]:4d}{delta}")
    if note:
        print(f"  note: {note}")


if __name__ == "__main__":
    main()
