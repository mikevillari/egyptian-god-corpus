#!/usr/bin/env python3
"""Lint the retellings before every build.

The retelling is deliberately looser prose, but three rules are absolute:
no citation keys (it is synthesis, not attestation), no cross-entry markdown
links (they are for the entry files), and no 06-EDITORIAL-STANDARD blacklist
phrases.

    python3 scripts/lint-retellings.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "retellings"

# A blacklisted phrase wrapped in quotation marks is being quoted, usually in order to
# criticise it — the Neith retelling names "the Egyptians believed" as the wrong shape of
# sentence, and the linter flagged the criticism as the offence. Mention is not use.
# Citation keys and cross-entry links are exempt from this: those are wrong in any framing.
MENTION = re.compile(r'[\u201c"\u2018\']([^\u201d"\u2019\']{0,60})[\u201d"\u2019\']')


def is_mention(text, match):
    return any(m.start() < match.start() and match.end() <= m.end()
               for m in MENTION.finditer(text))


ALWAYS_WRONG = 2  # first two CHECKS entries are never excused by quoting

CHECKS = [
    (re.compile(r"\[[a-z0-9-]+-\d{4}[a-z]?\]"), "citation key — retellings carry no keys"),
    (re.compile(r"\[[^\]]+\]\([^)]+\.md\)"), "cross-entry markdown link"),
    # word boundaries: plain substring matching false-positives on "courtier about"
    (re.compile(r"\bTier [ABC]\b"), "'Tier A/B/C' — spell it out"),
    (re.compile(r"\bthe corpus\b", re.I), "'the corpus' — addresses the project, not the reader"),
    (re.compile(r"\bthis project\b", re.I), "'this project'"),
    (re.compile(r"\bthe site\b", re.I), "'the site'"),
    (re.compile(r"\b(next|deep|second) pass\b", re.I), "queue-status talk"),
    (re.compile(r"\bshrouded in mystery\b", re.I), "blacklisted cliché"),
    (re.compile(r"\bancient mysteries\b", re.I), "blacklisted cliché"),
    (re.compile(r"\bthe Egyptians believed\b", re.I),
     "'the Egyptians believed' — which Egyptians, when, where"),
]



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
    files = sorted(SRC.glob("*.md"))
    if not files:
        print("no retellings yet")
        return

    entries = json.loads((ROOT / "data" / "entries.json").read_text())["entries"]
    # ⚠ audit entries were originally excluded on the grounds that a retelling needs a
    # story and an unverifiable name has none. That was wrong for this class: an audit
    # entry's content *is* the investigation, and several are the best narratives in the
    # corpus — Sokar, whom Mariette denied was a god at all; Astennu, where Budge
    # contradicts himself; Hermanubis, whose retelling is now a retraction after Plutarch
    # was fetched and did not contain the passage Budge attributed to him. A page that
    # shows its own correction is worth more than one that quietly deletes it.
    # ...but not *every* audit entry. The generated contamination stubs (a name from an
    # unacceptable aggregate source, investigated and unsupported) genuinely have no
    # story — widening to all of them created 21 items of false debt in one go. The
    # distinguishing mark is the generator's own header comment: hand-written audits do
    # not carry it.
    def hand_written_audit(slug):
        f = ROOT / "entries" / f"{slug}.md"
        # Two markers mean "this came out of a pattern, not out of reading a source":
        #   generated: — a script in scripts/ writes it and can rewrite it.
        #   templated: — a human filled a shared skeleton during a numbered pass.
        # Both disqualify an audit from a retelling, because a retelling needs a story
        # and a form letter does not have one. The second marker replaced 42 files that
        # claimed to be "generated" by a batch rather than a script (C454); testing only
        # for the first would have made all of them eligible overnight.
        head = f.read_text()[:300] if f.exists() else ""
        return f.exists() and not re.search(r"<!--\s*(generated|templated):", head)

    eligible = {e["slug"] for e in entries
                if e.get("grade") in ("full", "partial")
                or (e.get("grade") == "audit" and hand_written_audit(e["slug"]))}
    known = {e["slug"] for e in entries}

    problems = 0
    total_words = 0
    for f in files:
        slug = f.stem
        text = f.read_text()
        body = "\n".join(l for l in text.splitlines() if not l.strip().startswith((":", ">")))
        words = len(body.split())
        total_words += words

        issues = []
        if slug not in known:
            issues.append("no entry with this slug")
        elif slug not in eligible:
            issues.append("entry is not ● full or ◐ partial — retellings need a story to retell")
        if not 350 <= words <= 1400:
            issues.append(f"{words} words (target 600–1000)")
        for i, (rx, msg) in enumerate(CHECKS):
            for m in rx.finditer(body):
                if i >= ALWAYS_WRONG and is_mention(body, m):
                    continue
                issues.append(f"{msg}: “{m.group(0)}”")

        if issues:
            problems += len(issues)
            print(f"\n{f.name}")
            for i in issues:
                print(f"  ! {i}")

    print(f"\n{len(files)} retellings · {total_words:,} words · "
          f"median {sorted(len(f.read_text().split()) for f in files)[len(files)//2]} words")
    have = {f.stem for f in files}

    # Members of a divine company whose narrative treatment lives on the group
    # page are not orphans. Writing a 700-word story for each of eight
    # interchangeable primeval abstractions would mean inventing seven of them —
    # the group page carries the comparative argument instead, which is both
    # honest and better reading. Deliberate editorial policy, not a gap.
    by_group = {}
    for e in entries:
        if e["slug"] in eligible and e["slug"] not in have and e.get("group"):
            by_group.setdefault(e["group"], []).append(e["slug"])
    covered = {s for slugs in by_group.values() for s in slugs}

    orphans = sorted(eligible - have - covered)
    print(f"coverage: {len(have)}/{len(eligible)} eligible entries"
          + (f" (+{len(covered)} covered by a group page)" if covered else ""))
    for group, slugs in sorted(by_group.items()):
        print(f"  via {group}: {', '.join(sorted(slugs))}")
    if orphans:
        print(f"still to write ({len(orphans)}): {', '.join(orphans)}")
    if problems:
        print(f"\n{problems} issue(s) — fix before building")
        sys.exit(1)
    print("clean")


if __name__ == "__main__":
    main()
