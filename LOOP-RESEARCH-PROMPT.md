# ⚠ STANDING INSTRUCTION FROM MICHAEL — REPORT THE REMAINING COUNT FIRST

**OPEN EVERY BATCH SUMMARY WITH THE NUMBER OF STUBS LEFT.** Requested 2026-07-30. Michael
wants progress visible at a glance without reading the report.

`loop-status.py` now prints it as the first thing in its output:

    >>> 82 STUBS TO COMPLETE

**That line, or its current number, is the first line of every batch summary.** When it
reaches zero the script prints `0 STUBS TO COMPLETE — the corpus is done` and the loop
stops (`ScheduleWakeup stop: true`).

---

# ⚠ STANDING INSTRUCTION FROM MICHAEL — outranks any batch priority

**Sweep every remaining stub.** Approved 2026-07-29 ("Sweep the 366 too") and
reaffirmed 2026-07-30. `python3 scripts/triage-stubs.py --tier all` triages all
stubs against the archive and writes `data/stub-triage.json`; **the `findable`
verdicts are the work queue.**

This was run and then left unused for thirteen batches while the loop did other
things (C334). A self-perpetuating prompt keeps doing whatever it did last, so
this line sits at the top of the file to outlast that. **Do not let a batch
priority displace it without Michael saying so.**

---

# The research loop — authoritative spec

**This file is the loop.** Read it at the start of every iteration. The wake-up
prompt deliberately says almost nothing, because a prompt that carries its own
state grows every batch and drifts from what is actually true. The state lives in
`scripts/loop-status.py`; the method lives here.

Rewritten 2026-07-29, after four batches, when the strategy changed from working
the stub tiers to expanding the census groups.

---

## Every iteration, in order

### 1. Orient (two commands)

```
python3 scripts/sweep-conflicts.py      # MUST be first — see §Hazards
python3 scripts/loop-status.py
```

`loop-status.py` prints the grade counts, which census groups remain, the stub
tiers, link integrity, and whether the loop is complete. It is the single source
of truth for "how much is left." Do not reconstruct that from memory.

### 2. Pick the work

**Groups before stubs.** A group expansion yields several entries plus a page
from one already-archived source section; a stub yields one entry. `loop-status`
names the next unexpanded group.

Take the next group unless there is a stated reason not to. If a group turns out
to have **no recoverable roster** in `sources-texts/`, add it to `NO_ROSTER` in
`scripts/loop-status.py` with a one-line reason and move on — recording a
negative result is real work, and it stops the audit being repeated.

When the groups are exhausted, work `data/research-priority.json` in tier order
(substantial, then moderate), preferring names other pages already reference.
Skip the `thin`, `no article` and `mislinked` tiers entirely.

One iteration = one coherent unit. That is usually one group, or 3–4 stubs. It is
not a fixed number of entries: batch 4 wrote eight because the Ogdoad is eight,
and splitting it would have been worse work.

### 3. Research

In this order, and stop when you have enough:

1. `python3 scripts/lookup.py <name>` — searches the archived sources. The
   consonantal-skeleton matcher finds Budge-era spellings: Geb→Seb/Keb,
   Atum→Tem/Temu, Sobek→Sebek, Wadjet→Uatchet. **It also produces false
   positives** — Atum matched "Atuma", a Syrian god. Always read the surrounding
   text before trusting a skeleton hit.
2. The extracted rosters in `data/` (assessors, Amduat hours, Book of Gates,
   Budge index).
3. Public-domain primary texts online. Archive anything new into
   `sources-texts/`.
4. Modern scholarship — **cite, never copy**.

**Aggregate lists never establish attestation.** A name on a list of names is not
evidence that a deity existed; it is evidence that someone made a list.

### 4. Write

Per `ENTRY-FORMAT.md`, with a full Primary attestations table. Group members also
get a `**Group:**` line pointing at the group page.

**Grade honestly, and grade down when the evidence is thin.** The precedents:

- **Bastet** — graded down rather than include unsourceable material, and said
  in prose what was declined.
- **Tefnut** — ◐ partial because nearly every attestation is joint with Shu; the
  famous Nubia story is in no archived source, so the retelling *summarises it in
  order to refuse it*.
- **Kerh / Kerhet** — ◐ partial, with the instability of their names recorded as
  the finding rather than hidden.

A grade rises **only** when a new attestation is found. Never because the prose
got better.

### 5. Group pages

The pattern, established by the Ogdoad and the Four Sons:

- `pages/<group-slug>.md` carries the comparative argument, the roster table, and
  the scholarly disputes.
- Register the route in **both** files, or it will not build:
  - `site/md.py` → `PAGE_ROUTES`, `PAGE_TITLES`
  - `site/build.py` → `PAGE_DESCRIPTIONS`, `RELATED_ROUTES`, `DOC_PAGES`
- **Never add anything to the top nav.** Standing constraint: the site must not
  become chaotic. Group pages are reached from their member entries.

Group members do **not** need individual retellings. The group page is their
narrative treatment, and `lint-retellings.py` knows this via the `group` field.
Writing 700 words each for eight interchangeable primeval abstractions would mean
inventing seven of them.

### 6. Retellings

Any entry reaching ● full or ◐ partial that is *not* a group member earns one, per
`07-RETELLING-FORMAT.md`. 600–1000 words. No citation keys. **No cross-entry
markdown links.** Avoid the phrase "this project" — the lint blacklists it.

### 7. Log findings

Every non-fixed observation goes to `08-RETELLING-FINDINGS.md` **the same
session**, in the right section (A–E). This is not optional and it is not
deferrable; the findings file is where the corpus's own conclusions accumulate,
and several site pages now exist because a finding got logged.

If you fix something on the spot, don't log it. If you notice something and move
on, log it.

### 8. Close out

```
python3 scripts/build-json.py
python3 scripts/lint-retellings.py     # must be clean
python3 scripts/rank-research.py
python3 site/build.py
python3 scripts/check-links.py         # must report 0 broken
python3 scripts/check-assets.py
python3 scripts/track-grades.py
python3 scripts/loop-status.py         # confirm the state moved
```

Then update `03-RESEARCH-QUEUE.md` with what the batch did, and schedule the next
iteration.

### 8a. Pacing — process, not clock

**Always schedule the next iteration at `delaySeconds: 60`, the minimum.**

This loop waits on nothing external. There is no build queue, no CI, no remote job —
the only thing that determines when the next batch can start is whether the previous
one has finished, and it has, because you are at step 8. A longer delay is pure idle
time.

Earlier batches used 1500s out of habit. That was wrong and Michael called it: the
cadence should be driven by the work completing, not by a clock. 60 seconds is the
floor the tool allows, so it is the correct value, and iterations chain effectively
back to back.

The **only** reason to use a longer delay is if a batch genuinely ends up blocked on
something outside this repo — a download in progress, an external service. Say so in
the `reason` field if that ever happens.

### 9. Stop condition

`loop-status.py` computes it: **COMPLETE when every census group is expanded or
recorded as having no roster, and no substantial or moderate stub remains.**

When it prints COMPLETE, call `ScheduleWakeup stop: true`, send a
`PushNotification` with the outcome, and write a final summary into
`03-RESEARCH-QUEUE.md`.

---

## Hazards, each learned the hard way

- **`sweep-conflicts.py` runs first, always.** iCloud resurrects stale generated
  stubs over researched entries, and `build-json.py` will ingest them as real
  data. This has happened three times; once it silently inflated the corpus by
  three entries.
- **Build output is `site/dist.nosync`.** Never rename it to `dist/`. With the
  `.nosync` suffix a build takes 0.3s; without it, iCloud generated ~1,700
  conflict copies per build and the build hung indefinitely.
- **Never pipe `site/build.py` to `head`** — SIGPIPE leaves the build lock held.
  If a build hangs:
  ```
  pkill -9 -f site/build.py; rm -f site/.build.lock; python3 scripts/sweep-conflicts.py
  ```
- **A new entry field must be wired into `scripts/build-json.py` AND
  `site/build.py`.** The parser keeps only fields it knows and drops the rest
  silently, with no error. This happened to `**Group:**` — it vanished from eight
  entries and was caught only by inspecting the JSON.
- **Verify a `str.replace` patch landed** by grepping for the new string.
  Trailing-whitespace mismatches have silently no-op'd several edits.
- **Check a CSS custom property exists before using it.** `--accent-ink` was
  invented and did nothing; the palette is at the top of `main.css`.
- **Read a system's own documentation before accusing it.** Nu's missing slug was
  real; the conclusion that the census under-counted cosmological deities was
  wrong — "The Ogdoad" was in the census under `groups`, and `00-README.md` rule 6
  already documented that groups expand into rosters during research.

## What this loop is NOT for

- Not for flipping `NOINDEX = False`, choosing a domain, or setting `BASE_URL`.
  Those are Michael's decisions.
- Not for generating art. Art notes are written into entries; assets come from
  Codex. Regenerate `CODEX-ASSET-PROMPT.md` every few batches so the debt is
  visible.
- Not for adding nav items, restructuring the site, or changing the grade
  definitions.
- Not for writing retellings on stubs. A confident story above a "do not cite"
  banner is incoherent. Order is research → promote → retell.


## Scope change — 2026-07-29 (batch 35)

**The loop no longer stops at the moderate tier.**

It originally treated only the *substantial* and *moderate* stub tiers as work, on the
reasoning that *thin*, *no article* and *mislinked* names were census filler with nothing
to find. When the moderate tier was nearly clear, Michael asked how close the project
was; the honest answer required actually testing that assumption rather than restating
it.

`triage-stubs.py --tier all` was run against all 395 remaining stubs:

| | findable | marginal | absent |
|---|---|---|---|
| **all tiers** | **87** | **50** | 258 |

**The assumption was wrong for 87 names.** They have material sitting in sources already
on disk that nobody has read.

So the stop condition is now: **every stub either researched or written up as
`searched-not-found`.** Michael chose this over stopping at the old line, and over
pivoting to launch prep, precisely so that "every census name was actually checked" is a
statement the corpus can make truthfully rather than an assumption it inherited.

### How to work it

1. **`data/stub-triage.json` is the work list** — 395 rows, each with tier, hit count,
   best variant spelling and best source. Sorted by hits descending.
2. **Findable first, in hit order.** Read the context every time (C118): the count says
   where to read, not what is there, and it understates as often as it overstates.
3. **Grade honestly.** Most of these will be ○ name-only. That is a result. A name-only
   entry stating *attested at Unas 644 and nowhere else in the archive* beats a stub.
4. **The 258 absent get `searched-not-found` entries** — what was searched, on what date,
   with which terms, and **which specific source would recover it**. Generate these in
   bulk from the triage JSON rather than by hand; hand-writing 258 pages is not a good
   use of the loop, and the format is regular enough to template.
5. **Run `scripts/check-duplicates.py` before writing any entry.** Nine of the last
   batch's cleared stubs were never work — five duplicates, four already-written names.
6. **Marginal (50) is a judgement tier.** One hit is usually an index line or a false
   positive. Read it, then decide between ○ name-only and `searched-not-found`.


## The singular/plural rule — adopted 2026-07-30 (batch 42)

Budge's transliterations mark the Egyptian plural with **-u** or **-iu**. The census
carries several names in both numbers, and the question kept recurring: one entry or two?

**The rule: two census names differing only by a plural ending are ONE entry, unless the
sources attest a singular individual and a collective as separate referents.**

Spelling alone never justifies a second entry. The test is whether the *sources* have two
things.

**Worked cases.**

- `khemi` / `khemiu` — **one.** Both entries read "the 22nd assessor", both give the Lake
  of Kaui, and BD 125 has exactly one figure there. Merged.
- `khnemiu` vs `khnum` — **not a counterexample**, though it looks like one. The Khnemiu
  are "a company of four… **unrelated to Khnum**, despite the near-identical
  transliteration." That is a **homonym**, not a number pair, and it does not license
  splitting genuine plurals.
- `neb-t-ankh` / `neb-t-ankhiu` — **left open.** One hit each in the Book of Am-Tuat and
  the passage has not been read. Guessing under the rule would be applying it to evidence
  nobody has looked at, which is the error the rule exists to prevent.

**And a related trap, from the same pass:** not every name in a divine-name list is a
divine name. BD 125 introduces each assessor by locality — "who comest forth from the
Lake of Kaui", "from Urit" — so a scraper harvests **forty-two gods and forty-two
places**. `urit` reached the census that way. Before writing any thin-tier entry, check
it is not a toponym.


## The companies rule — adopted 2026-07-30 (batch 56)

Group expansion keeps producing complete rosters: the Assessors of Maat (42), the Gate
deities, the Hours, the Ninth Division's three companies of twelve, the Eighth Division's
Circle occupants. The question deferred three times was whether every roster member gets
an individual entry. **Decided:**

**A roster member gets its own entry only if the sources say something about it that is
not true of its company.**

Not "is it named" — naming is what a roster does. The test is **differentiation**.

**Worked cases, both directions.**

- **The Assessors of Maat get entries.** Each has a *different sin* and a *different
  locality* — "who comest forth from the Lake of Kaui," "I have not encroached upon sacred
  times." Forty-two distinct statements; the roster is a list of individuals.
- **The Gate deities get entries.** Each gate has its own doorkeeper, watcher and herald,
  by name and by office. Differentiated by function.
- **The Seven Hathors do not.** They speak "with one mouth," have no individual names in
  the sources, and no separate acts. [The page](pages/the-seven-hathors.md) says so
  explicitly, and inventing a roster would be inventing evidence.
- **The Ninth Division's twelve goddesses do not.** Named, but the text gives one
  description for all twelve — they come to life together when Ra calls, and their work is
  collective speech. **A name plus a position in a list is not differentiation.**
- **The Ninth Division's twelve gods do not.** Same: one description, one address from Ra,
  one collective function.
- **The twelve uraei do not.** Same posture, same act, same fire.
- **The Eighth Division's Circle occupants are the interesting case, and they DO** — but
  only because they are **already major gods with their own entries**. Tem, Khepera, Shu,
  Tefnut, Geb, Nut, Osiris, Isis, Horus do not need new pages; they need a **link** from
  their existing entry to the division page, which is what they got.

**What this means in practice.** A roster that is genuinely a list of individuals is
expanded into entries. A roster that is a single collective with twelve labels gets **one
page, the full list of names on it, and no stubs**. The names are still recorded, still
searchable, still visible — they simply do not each get a page saying "one of twelve,
nothing further known."

**Why this is the right side to err on.** The corpus already carries ~360 stubs. Adding
36 more that each say "named in a roster; no individual attestation" would inflate the
page count while lowering the average page's worth, and it would misrepresent the sources:
**a company that acts with one voice is one thing, and filing it as twelve implies a
distinctness Egypt did not record.**
