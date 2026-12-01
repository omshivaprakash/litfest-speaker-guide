#!/usr/bin/env bash
# Publish whatever an automatic job changed, but only if it is safe: validate the data and run the browser tests first.
# Everything passes -> straight to main. Anything fails -> a branch and a pull request for a person. Nothing changed -> nothing happens.
# Usage (in GitHub Actions, after the job's changes): bash tools/ci_gate.sh "Commit message"
set -u
MSG="${1:-Automatic refresh}"
if ! git status --porcelain | grep -q .; then echo "nothing to publish"; exit 0; fi
ok=1
python3 tools/validate.py || ok=0
if [ "$ok" = 1 ]; then
  npm i --no-save playwright axe-core >/dev/null 2>&1
  npx playwright install --with-deps chromium >/dev/null 2>&1
  (python3 -m http.server 8765 >/dev/null 2>&1 &)
  sleep 2
  node tests/run.js || ok=0
fi
git config user.name "litfest-refresh"
git config user.email "actions@users.noreply.github.com"
if [ "$ok" = 1 ]; then
  git add -A
  git commit -m "$MSG"
  git pull --rebase origin main
  git push origin HEAD:main
else
  B="auto/$(echo "$MSG" | tr -c 'A-Za-z0-9' '-' | cut -c1-30)$(date -u +%F-%H%M)"
  git checkout -b "$B"
  git add -A
  git commit -m "$MSG (needs review)"
  git push origin "$B"
  gh pr create --base main --head "$B" --title "$MSG needs review" --body "The automatic job changed data but validation or the browser tests failed, so it was not published. See the workflow log."
fi
