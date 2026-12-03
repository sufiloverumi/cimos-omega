#!/usr/bin/env bash
# Durable publish ledger on its own branch `omega-ledger` (never main). A non-fast-forward push is rejected by git,
# so two runs can never both win: that is the compare-and-swap. Usage: ledger_sync.sh checkout | push
set -euo pipefail
BR=omega-ledger
SEED="$(dirname "$0")/../publish_ledger_seed.json"
case "${1:-}" in
  checkout)
    URL="https://x-access-token:${GH_TOKEN}@github.com/${GITHUB_REPOSITORY}.git"
    rm -rf ledger
    if git ls-remote --exit-code --heads "$URL" "$BR" >/dev/null 2>&1; then
      git clone --quiet --depth 1 --branch "$BR" "$URL" ledger
    else
      ROOT="$PWD"
      mkdir ledger
      (
        cd ledger
        git init -q -b "$BR"
        git remote add origin "$URL"
        cp "$ROOT/$SEED" publish_ledger.json
        git add publish_ledger.json
        git -c user.name=omega-ledger -c user.email=omega-ledger@users.noreply.github.com commit -q -m "ledger: seed from live Buffer reconciliation (8 drafts)"
        [ "${LEDGER_NO_PUSH:-0}" = 1 ] || git push -q origin "$BR"
      )
    fi
    # production ledger (render route) lives next to the publish ledger; created empty, committed on first push
    [ -f ledger/production_ledger.json ] || printf '{"produced": {}, "requests": {}, "schema": 1}\n' > ledger/production_ledger.json
    echo "ledger items: $(python3 -c 'import json;print(len(json.load(open("ledger/publish_ledger.json"))["items"]))')"
    echo "produced: $(python3 -c 'import json;print(len(json.load(open("ledger/production_ledger.json"))["produced"]))')"
    ;;
  push)
    cd ledger
    MAN=$(for m in ../omega-one/batch-*/batch_*_jobs_manifest.json; do [ -f "$m" ] && printf -- '--manifest %s ' "$m"; done; true)
    ARGS="--production production_ledger.json --publish publish_ledger.json --registry ../omega-one/recovery-2026-11-27/channels/six_channel_registry.json"
    git add publish_ledger.json production_ledger.json
    if git diff --cached --quiet; then
      # ledgers unchanged: only repair a stale or missing derived state.json, otherwise nothing to do
      PYTHONPATH=../src python3 -m cimos_control.ops_state check $ARGS --state state.json >/dev/null 2>&1 && exit 0
      echo "state.json stale or missing: repairing" >&2
    fi
    # derived handover view, regenerated from the ledgers being committed; a failure here never blocks the ledger push
    # shellcheck disable=SC2086
    if PYTHONPATH=../src python3 -m cimos_control.ops_state build $ARGS $MAN --ledger-commit "$(git rev-parse HEAD 2>/dev/null || true)" --out state.json.tmp; then
      mv state.json.tmp state.json; git add state.json
    else
      rm -f state.json.tmp; echo "state.json not refreshed (ledger push continues)" >&2
    fi
    # one consolidated human/operator report (deterministic, offline); a failure here never blocks the ledger push
    # shellcheck disable=SC2086
    if PYTHONPATH=../src python3 -m cimos_control.ops_report $ARGS $MAN --analytics analytics.json --out REPORT.md.tmp; then
      mv REPORT.md.tmp REPORT.md; git add REPORT.md
    else
      rm -f REPORT.md.tmp; echo "REPORT.md not refreshed (ledger push continues)" >&2
    fi
    git diff --cached --quiet && exit 0
    git -c user.name=omega-ledger -c user.email=omega-ledger@users.noreply.github.com commit -q -m "ledger: ${GITHUB_RUN_ID:-local} $(date -u +%FT%TZ)"
    git push -q origin "HEAD:$BR"
    ;;
  *) echo "usage: $0 checkout|push" >&2; exit 2;;
esac
