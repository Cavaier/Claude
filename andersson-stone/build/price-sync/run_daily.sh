#!/usr/bin/env bash
# Ring price update, run every 3 hours on Railway by job.sh (approved by the owner 30 Dec 2026; see HANDOFF.md). Needs GOOGLE_ADS_* and ANDERSSON_* env vars.
# Hidden page price (shop metafield) and Google ad prices come from the same readings. Exit 0 = all fine.
# Usage: run_daily.sh <workdir>
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; W="${1:?workdir}"; mkdir -p "$W"; cd "$HERE"
python3 -c "
import json; from sh import gql
r=gql('{products(first:250, query:\"product_type:setting status:active\"){nodes{handle}}}')
json.dump([n['handle'] for n in r['data']['products']['nodes']], open('$W/handles.json','w'))"
node diamond_mins.js "$W/mins.json"
node settings.js "$W/handles.json" "$W/settings.json"
python3 set_diamond_from.py "$W/mins.json"
python3 sync.py "$W/mins.json" "$W/settings.json" "$W" --tolerance=0.003
node check_pages.js
echo "DAILY UPDATE OK"
