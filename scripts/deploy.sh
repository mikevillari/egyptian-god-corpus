#!/bin/bash
# Deploy the built site to SiteGround over rsync, on the same pattern as nightparade.
#
# DRY RUN BY DEFAULT. Nothing is written to the server unless you pass --live.
# That is deliberate: this uses `rsync --delete`, which removes anything on the
# server that is not in the local build. Pointed at the wrong directory that
# empties a website, and the mistake is not visible until someone loads the page.
#
#   ./scripts/deploy.sh            # dry run — shows exactly what would change
#   ./scripts/deploy.sh --live     # actually push
#
# Setup, once:
#   1. Add ~/.ssh/siteground_netjeru.pub in SiteGround → Devs → SSH Keys Manager
#   2. Fill in HOST_ALIAS below and add the matching stanza to ~/.ssh/config
#   3. Confirm REMOTE_DIR is the document root for the domain, not the account root
set -euo pipefail
cd "$(dirname "$0")/.."

HOST_ALIAS="netjeru"                      # the Host name in ~/.ssh/config
REMOTE_DIR="~/www/netjeru.org/public_html"  # SiteGround document root — VERIFY THIS
LOCAL_DIR="site/dist.nosync/"             # trailing slash matters to rsync

LIVE=0
[ "${1:-}" = "--live" ] && LIVE=1

# ---- refuse to deploy something that has not been checked -------------------
echo "==> rebuilding"
python3 scripts/build-json.py >/dev/null
python3 site/build.py >/dev/null

echo "==> running checkers"
fail=0
for c in check-links check-pages check-art lint-retellings check-duplicates check-sources smoke-test; do
  if ! python3 "scripts/$c.py" >/tmp/netjeru-$c.log 2>&1; then
    echo "    FAILED: $c  (see /tmp/netjeru-$c.log)"
    fail=1
  fi
done
if [ "$fail" -ne 0 ]; then
  echo "!! checkers failed — not deploying."
  exit 1
fi
echo "    all clean"

# ---- launch-state warnings, not blockers ------------------------------------
if grep -qE '^NOINDEX = True' site/build.py; then
  echo "!! NOINDEX is True: every page will carry <meta name=robots content=noindex>"
  echo "   and no sitemap is written. Fine for a staging push; wrong for launch."
fi
if grep -qE '^BASE_URL = ""' site/build.py; then
  echo "!! BASE_URL is empty: no canonical tags, no OpenGraph image URLs, no sitemap."
fi

# ---- push -------------------------------------------------------------------
# --delete removes anything on the server not in the local build, so everything the
# server owns and we do not must be excluded explicitly.
#
#   .well-known/  Let's Encrypt writes ACME challenge files here to issue and RENEW the
#                 SSL certificate. Deleting it breaks HTTPS at the next renewal, silently,
#                 up to 90 days after the deploy that caused it. Never sync it away.
#   Default.html  SiteGround's "Under construction" placeholder. Harmless to leave; it is
#                 not served once index.html exists. Remove it by hand when you are ready.
RSYNC_OPTS=(-avz --delete --human-readable
            --exclude ".DS_Store" --exclude "*.map"
            --exclude ".well-known/" --exclude "Default.html")

if [ "$LIVE" -eq 1 ]; then
  echo "==> LIVE push to $HOST_ALIAS:$REMOTE_DIR"
  rsync "${RSYNC_OPTS[@]}" "$LOCAL_DIR" "$HOST_ALIAS:$REMOTE_DIR"
  echo "==> done"
else
  echo "==> DRY RUN to $HOST_ALIAS:$REMOTE_DIR  (nothing will be written)"
  rsync "${RSYNC_OPTS[@]}" --dry-run "$LOCAL_DIR" "$HOST_ALIAS:$REMOTE_DIR"
  echo
  echo "Dry run only. Re-run with --live to push."
  echo "Check the deletions above carefully before you do."
fi
