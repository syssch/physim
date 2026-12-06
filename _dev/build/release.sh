#!/usr/bin/env bash
# Build the whole site into _dev/site, add any missing thumbnails, then copy it over the repo root.
# Afterwards: review `git status`, commit, push. GitHub Pages serves the repo root of `main`.
set -euo pipefail
cd "$(dirname "$0")"
[ -d node_modules ] || npm ci
python3 build.py
python3 thumbs.py      # only screenshots sims that have no thumbnail yet
python3 build.py       # rebuild so the home page picks up new thumbnails
cp -r ../site/. ../../
echo "Site copied to repo root. Now: git status / git add -A / git commit / git push"
