#!/usr/bin/env bash
# Read-only preservation of the 7 GitHub Actions artifacts. Run on YOUR machine where `gh` is logged in.
# Uses the REST artifact download only: no workflow run, no Actions minutes, nothing is modified.
# Expected total about 1.8 MB. Earliest expiry: 2026-12-09T18:45Z.
set -euo pipefail
REPO="sufiloverumi/cimos-omega"
OUT="${1:-./cimos-artifacts-2026-11-27}"
IDS="10167877264 10168018290 10168043419 10365714305 10366750511 10366755902 10367640700"
mkdir -p "$OUT"
for id in $IDS; do
  gh api "repos/$REPO/actions/artifacts/$id" --jq '[.id,.name,.size_in_bytes,.expired]|@tsv' > "$OUT/$id.meta.tsv"
  if [ "$(cut -f4 "$OUT/$id.meta.tsv")" = "true" ]; then echo "EXPIRED $id"; continue; fi
  gh api "repos/$REPO/actions/artifacts/$id/zip" > "$OUT/$id.zip"
  unzip -tq "$OUT/$id.zip" >/dev/null && echo "OK zip-integrity $id" || { echo "CORRUPT $id"; exit 1; }
done
( cd "$OUT" && sha256sum *.zip | tee SHA256SUMS )
echo "Done. Keep $OUT somewhere durable (Drive or local disk) and send SHA256SUMS back."
