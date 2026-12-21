#!/usr/bin/env bash
# Rebuild all map data. Run from the repository root.
set -euo pipefail
python3 scripts/fetch_taiwan.py
python3 scripts/fetch_world.py
node scripts/geocode.js
rm -f site/world/*.json.tmp
python3 scripts/build_world.py
date -u -d '+8 hours' +'{"updated":"%Y-%m-%d"}' > site/meta.json
