#!/usr/bin/env bash
# Daily ring price sync for Andersson Stone (see HANDOFF.md). Needs GOOGLE_ADS_* and ANDERSSON_* env vars.
# Usage: andersson-stone/build/price-sync/run_daily.sh <workdir>
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; W="${1:-$(mktemp -d)}"; mkdir -p "$W"
cd "$HERE"
python3 -c "
import json; from sh import gql
r=gql('{products(first:250, query:\"product_type:setting status:active\"){nodes{handle}}}')
json.dump([n['handle'] for n in r['data']['products']['nodes']], open('$W/handles.json','w'))"
node collect.js "$W/collect.json" "$W/handles.json"
python3 sync.py "$W/collect.json" "$W"
node qc_cart.js "$W/collect.json" "$W/qc_pages.json" 2 --no-cart
python3 qc_report.py "$W/collect.json" "$W/qc_pages.json"
