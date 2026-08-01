#!/bin/bash
# Retire the two dead markdown files (C264).
#
# `pages/the-twelve-hours.md` and `pages/the-assessors-of-maat.md` are NOT the source
# of /hours/ and /assessors/. Those routes are built by render_hours() and
# render_assessors() in site/build.py, which read JSON and do work markdown cannot
# express — per-hour depth gradients, background art layering, jump navigation,
# OCR-suspect flags. Porting them to DOC_PAGES would have destroyed both pages;
# batch 62 reversed that plan after reading the renderers.
#
# The unique prose from the-twelve-hours.md ("Two books, one night", and the line
# about solar and Osirian religion being two halves of one mechanism) was salvaged
# into render_hours() before writing this script. Check the-assessors-of-maat.md for
# anything worth salvaging BEFORE running this.
#
# Deletions must run natively — the assistant sandbox blocks them (CLAUDE.md).
set -euo pipefail
cd "$(dirname "$0")/.."
for f in pages/the-twelve-hours.md pages/the-assessors-of-maat.md; do
  if [ -f "$f" ]; then echo "removing $f"; rm "$f"; else echo "already gone: $f"; fi
done
echo
echo "Now rebuild and confirm nothing broke:"
echo "  python3 site/build.py && python3 scripts/check-links.py && python3 scripts/check-pages.py"
