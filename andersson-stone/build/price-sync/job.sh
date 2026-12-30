#!/usr/bin/env bash
# Railway entry point: runs the ring price update, tries once more if it fails, and exits 1 if both fail,
# which marks the run as crashed in Railway and sends its failure warning.
# TEST_FAILURE=1 fails on purpose without touching anything (to test the warning).
set -u
cd "$(dirname "$0")"
if [ "${TEST_FAILURE:-}" = 1 ]; then echo "TEST: failing on purpose, no prices touched"; exit 1; fi
for v in ANDERSSON_CLIENT_ID ANDERSSON_CLIENT_SECRET GOOGLE_ADS_CLIENT_ID GOOGLE_ADS_CLIENT_SECRET GOOGLE_ADS_REFRESH_TOKEN; do
  if [ -z "${!v:-}" ]; then echo "NOT SET UP YET: $v is missing, nothing done"; exit 0; fi
done
for try in 1 2; do
  echo "Try $try, $(date -u +%FT%TZ)"
  if timeout 3000 bash run_daily.sh "/tmp/work$try"; then exit 0; fi
  echo "Try $try failed"; [ "$try" = 1 ] && sleep 90
done
echo "RING PRICE UPDATE FAILED"; exit 1
