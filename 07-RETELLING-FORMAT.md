# The Retelling — format and register

Commissioned 2026-07-29, ported from the Night Parade folklore pass.

## Why this exists

The attested prose is accurate and hard to enjoy. "What the texts say" is
citation-dense by design — `[budge-1901]`, `[sethe-1908]`, period qualifiers on
every clause — and an ordinary reader has to decode a paragraph two or three
times to get the story out of it.

The retelling is the **on-ramp**. It sits at the top of the entry, above
everything else, and tells the story the way you would tell it to someone
interested. It is drawn from the most credible popular and scholarly accounts
and is **explicitly labelled as synthesis** rather than keyed to primary texts.

It is not a lowering of standards. It is a different job, done in the open.

## Where it goes

`retellings/<slug>.md` — one file per entry, source of truth. Picked up by
`scripts/build-json.py` into `entries.json` as `retelling`, rendered by
`site/build.py` above the Overview.

## Which entries get one

**Grades ● full and ◐ partial only.** A retelling for a ☐ stub would be
invention, and a retelling for a ⚠ audit entry would dress up a name that could
not be traced. Those pages have nothing to retell, and saying so is the point.

**The one exception, established in practice:** an ⚠ audit entry may carry a
retelling when the story being told *is the audit* — a name searched and not
found (Upast), a scholar's claim tested and refuted (Sokar), a source
attribution that fell apart on fetching the source (Hermanubis). The retelling
narrates the method and refuses the myth; it never supplies the story the
record lacks.

As entries are researched and promoted, they become eligible. Coverage is
derived, never listed: todo = full/partial entries minus `retellings/<slug>.md`,
**minus entries whose group page already carries the story** — a member of the
Four Sons, the Ogdoad, the Gate Deities or another roster is covered by its
group page and does not need a second telling. `scripts/lint-retellings.py`
computes this and prints what is still to write.

## File format

Blank-line-separated blocks. A block opening `### ` renders as a subhead.
`*italic*` and `**bold**` only. **No citation keys. No cross-entry links.**

Optional leading directives, each on its own line before the prose:

```
:eyebrow: The idea, plainly
:heading: What Maat actually means
> Custom synthesis note, replacing the standard one.
```

Defaults, when no directive is given:

- **eyebrow** — `The myth, retold`
- **heading** — `The story as it is told`

Established alternatives:

| Material | Eyebrow | Heading |
|---|---|---|
| Gods with a narrative myth | `The myth, retold` | `The story as it is told` |
| Concepts and principles (Maat) | `The idea, plainly` | `What it actually means` |
| Beings with no myth or cult (Ammit) | `The figure, plainly` | `What she actually is` |
| Adversaries (Apophis) | `The adversary, plainly` | `What it actually is` |
| Places, objects, emblems | `The object, plainly` | `The story it carries` |

Where the default wording would misdescribe the material, retitle it — never
omit the block.

## Register

**Contractions and second person are allowed here.** This is a deliberate shift
from the entry prose. Write it the way you would say it.

- Target **600–1000 words**, 3–5 subheads.
- The `06-EDITORIAL-STANDARD.md` blacklist still applies: never "the corpus",
  "this project", "the site", "next pass", "Tier A/B/C".
- **Never launder speculation into story.** Where the popular version of a myth
  rests on Plutarch writing in Greek two thousand years later, say so in the
  prose — plainly, in the retelling's own voice. It reads better anyway.
- **Period honesty survives the register shift.** "By the New Kingdom" and "in
  the late temples" belong here too; they are not jargon, they are the plot.
- Documentary register (excavation, human remains, repatriation): sober, no
  atmosphere.
- Living practice: contemporary worship is described as contemporary, never
  blended into the ancient story.

## The standard synthesis note

Rendered above every retelling unless a `> ` override is given:

> **A retelling, not a translation.** What follows is the story as it is
> commonly told, drawn together from the better popular and scholarly accounts.
> It is not keyed to any single ancient text, and the ancient sources rarely
> agree with each other as neatly as a retelling has to. The attested record —
> with its sources, its gaps, and its disagreements — is below.

## Hard rule — catalogue every finding

Anything noticed while writing that is **not** being fixed on the spot goes into
`08-RETELLING-FINDINGS.md` **in the same session it is noticed**. Saying it in
chat does not count as recording it.

That includes: contradictions between sources, claims the retelling leans on
that the entry cannot support, gaps in the census, cross-entry patterns, and any
editorial invention. Nothing is fixed mid-pass; everything is reviewed together
when coverage is complete.

## Lint before every build

`python3 scripts/lint-retellings.py` — checks for citation keys, cross-entry
markdown links, and blacklist phrases. **Match "Tier A/B/C" with a word-boundary
regex**; plain substring matching false-positives on ordinary prose
("cour**tier a**bout").
