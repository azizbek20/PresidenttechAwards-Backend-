#!/usr/bin/env bash
# Wait for Vercel's deploy of one commit, then check that production answers.
#
# Vercel marks a deploy Ready without starting the app, so a crash on start
# shows only when a request arrives (2026-12-09: about 5 hours down).
#
# usage: bash scripts/check_production.sh <commit sha> [base url]
#        (needs gh signed in, or GH_TOKEN, and curl)
set -euo pipefail
sha=${1:?usage: check_production.sh <commit sha> [base url]}
url=${2:-https://eye-detect-backend.vercel.app}
repo=${GITHUB_REPOSITORY:-azizbek20/PresidenttechAwards-Backend-}

# Vercel reports each deploy as the commit status "Vercel", newest first.
state=none
for i in $(seq 1 60); do
  state=$(gh api "repos/$repo/commits/$sha/statuses" \
    --jq '[.[] | select(.context == "Vercel")][0] | "\(.state): \(.description)"')
  case "$state" in
    *"Ignored Build Step"*) echo "Vercel did not deploy $sha ($state)"; exit 0 ;;
    success:*) echo "Vercel deployed $sha ($state)"; break ;;
    failure:* | error:*) echo "::error::Vercel deploy of $sha failed ($state)"; exit 1 ;;
  esac
  [ "$i" = 60 ] && { echo "::error::no finished Vercel deploy of $sha after 10 min ($state)"; exit 1; }
  sleep 10
done

# shortcut: production cannot say which deploy answered, and Vercel moves the
# domain to a new deploy within seconds of Ready. If this ever passes against
# the old deploy, return the commit from /health/live and compare it here.
sleep 20
ok=0 code=000
for _ in $(seq 1 18); do
  code=$(curl -s -o /dev/null -m 20 -w '%{http_code}' "$url/health/live" || true)
  if [ "$code" = 200 ]; then
    ok=$((ok + 1))
    [ "$ok" = 3 ] && { echo "production $url/health/live -> 200, three times in a row"; exit 0; }
  else
    ok=0
  fi
  sleep 10
done
echo "::error::production $url/health/live answered $code after the deploy of $sha." \
  "Roll back first (Vercel -> Deployments -> last good deploy -> Instant Rollback), then fix."
exit 1
