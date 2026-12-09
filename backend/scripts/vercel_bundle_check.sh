#!/usr/bin/env bash
# Start the app from exactly the files Vercel deploys.
#
# Vercel uploads backend/ minus .vercelignore (gitignore rules), installs only
# requirements.txt, and runs the Python in .python-version. Tests and Docker
# see the whole repo, so a file the upload loses passes them and crashes
# production on its first request (2026-12-09: #40 dropped app/storage/).
#
# usage: bash scripts/vercel_bundle_check.sh      (needs git, curl and the
#        Python version in .python-version; PYTHON=... overrides the binary)
set -euo pipefail
cd "$(dirname "$0")/.."

work=$(mktemp -d)
trap 'kill "${server:-}" 2>/dev/null || true; rm -rf "$work"' EXIT
bundle=$work/bundle
mkdir "$bundle"
fail=0

# shortcut: git's matcher stands in for Vercel's; both follow gitignore rules.
git -c core.quotePath=false ls-files -ci --exclude-per-directory=.vercelignore |
  sort > "$work/dropped"
if grep '^app/' "$work/dropped"; then
  echo "::error::.vercelignore drops the app/ files above from the Vercel upload"
  fail=1
fi
git -c core.quotePath=false ls-files | sort | comm -23 - "$work/dropped" |
  tar -cf - -T - | tar -xf - -C "$bundle"

py=${PYTHON:-python$(cat .python-version)}
"$py" -m venv "$work/venv"
"$work/venv/bin/pip" install -q --disable-pip-version-check -r "$bundle/requirements.txt"

cd "$bundle"
run() {
  env -i PATH="$work/venv/bin:/usr/bin:/bin" HOME="$work" \
    EYE_MODE=demo EYE_MODEL_SOURCE=mock EYE_API_KEY=bundle-check \
    DATABASE_URL="sqlite:///$work/bundle.db" EYE_STORAGE=local \
    EYE_STORAGE_DIR="$work/storage" "$@"
}

# Every module, so one that production imports only on some requests counts too.
run python -c '
import importlib, pkgutil, app
for m in pkgutil.walk_packages(app.__path__, "app."):
    importlib.import_module(m.name)
print("bundle: every app module imports")'

port=18799
run python -m uvicorn app.main:app --port "$port" > "$work/server.log" 2>&1 &
server=$!
disown  # the EXIT trap stops it; no "Terminated" line
check() {  # path, expected status, extra curl args
  local code=000
  for _ in $(seq 1 30); do
    code=$(curl -s -o /dev/null -m 5 -w '%{http_code}' "${@:3}" "http://127.0.0.1:$port$1" || true)
    [ "$code" = "$2" ] && { echo "bundle: $1 -> $code"; return 0; }
    kill -0 "$server" 2>/dev/null || break
    sleep 1
  done
  echo "::error::bundle: $1 answered $code, expected $2"
  cat "$work/server.log"
  exit 1
}
check /health/live 200
check /health/ready 200
check /api/v1/analysis/types 200 -H "X-API-Key: bundle-check"
exit "$fail"
