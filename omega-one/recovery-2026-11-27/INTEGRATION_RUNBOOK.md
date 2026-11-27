# Integration runbook, 2026-11-27 (baseline: 446 tests at e9611dc; now see test count in the final report)
Nothing here enables a workflow, publishes, or spends money. 404 on the claim endpoint stays fail-closed (patch 0001).

## A. Buffer reconciliation (read-only, run on your machine or an authorized runner)
Manifest `seven_assets_recovery_manifest.json` (schema 3) holds your 8 post IDs: 4 DAAS-Business, 3 The Money Systems, plus the LLC duplicate (`6af52c7dcb4c7286fd0d715f`) marked HOLD. Offline fixtures are SYNTHETIC (shape from the repo's `GetPost` query), so they prove the logic, not Buffer's real state.
```
export BUFFER_API_KEY=...    # read-only use; one GetPost per ID, no retries, no writes
python3 - <<'PY'
import json
from cimos_control import buffer_reconcile as br
man = json.load(open("omega-one/recovery-2026-11-27/seven_assets_recovery_manifest.json"))
rep = br.reconcile(br.posts_from_manifest(man), br.live_lookup())
print(json.dumps(rep["counts"])); [print(r["post_id"], r["channel_key"], r["state"], r["action"], r["problems"]) for r in rep["rows"]]
json.dump(rep, open("buffer_reconcile_report.json", "w"), indent=2)
PY
```
Expected actions: SENT -> VERIFY_PUBLIC_ON_YOUTUBE; SCHEDULED -> KEEP_DO_NOT_TOUCH; DRAFT -> KEEP_DRAFT_UNPUBLISHED; error -> NEEDS_HUMAN_REVIEW_FAILURE; duplicate -> HOLD_DUPLICATE_HUMAN_DECIDES (INCIDENT if already sent). The code never deletes or edits a Buffer post. Send me `buffer_reconcile_report.json` (no secrets inside).

## B. Kokoro narration
Existing path `local_media.synthesize_voice` is kept (Kokoro only, no fallback). `narrate.py` adds a preflight that lists exactly what is missing and enforces the channel's script length (130-150 words). The proven install recipe is already in `daas-cloud-pilot.yml`: `pip install kokoro-onnx soundfile` plus two model files from the kokoro-onnx GitHub release (about 300 MB).
Local install (your machine): same two pip packages, download the two files, set `CIMOS_KOKORO_MODEL_PATH` / `CIMOS_KOKORO_VOICES_PATH`.

## C. One end-to-end command (job JSON: content_id, channel_key, title, description, script, scenes[{text, visual_intent}])
```
python -m cimos_control.produce_one produce --job job.json --out run1     # narrate -> voice QA -> render -> AV QA -> HOLD
# human watches run1/video.mp4, then:
python -m cimos_control.produce_one approve --record run1/record.json --human "Your Name" --notes "what you reviewed"
python -m cimos_control.produce_one deliver --record run1/record.json              # dry run, prints bucket/prefix/URL
R2_ACCOUNT_ID=... AWS_ACCESS_KEY_ID=... AWS_SECRET_ACCESS_KEY=... python -m cimos_control.produce_one deliver --record run1/record.json --execute
```
Gates verified by tests and a real CLI run: no Kokoro -> stops and names the missing files; a pure tone is rejected by the existing voice QA; delivery refused before approval; approval needs a name and notes; any change to the video after QA is refused; delivery counts only after a byte-for-byte read-back through the public URL; reruns are idempotent. Publishing is not part of this command.

## D. Minimum cloud configuration (proposed, unregistered)
`cloud/produce-one.workflow.yml`: manual dispatch only; `contents: read`; no secrets in the produce job; R2 secrets only in the deliver job (same secret names as existing workflows); all jobs of a run are produced in ONE job to share setup; inputs go through `env`, never inline in scripts; artifacts kept 2 days. To use: a human copies it to `.github/workflows/` in a reviewed PR. Not done.

## E. Runner minutes
| Item | Evidence |
|---|---|
| Existing pilot run 44204603909 (pip install kokoro-onnx, ~300 MB model download, one short Kokoro synthesis, ffmpeg render, upload) | MEASURED: job 55 s, billed 1 min (Actions API) |
| Existing canary run 44695204837 (render + R2 delivery check) | MEASURED: job 120 s, billed 2 min |
| 52 s fallback render and AV QA, 2-core sandbox | MEASURED: 19.6 s render + 5.1 s total AV QA (was 10.9 s before the fast scan) |
| Kokoro synthesis of a 140-word script on a runner | NOT MEASURED. Assumed 15-50 s |
| `pip install -e .` and pip cache effect, R2 upload time | NOT MEASURED |
Estimate per day for 12 videos, produced in one batch job: setup about 1 min + 12 x (15-50 s synthesis + about 25 s render/QA) = about 10-16 min, plus a deliver job of 2-3 min: **about 12-19 billed min/day, 360-570/month, 18-29% of 2,000 free minutes IF the plan is Free (plan UNKNOWN)**. One job per video would be about 3 billed min each, 36/day, about 1,080/month (54%): do not do that. All figures above are estimates until one real run is measured.
Unmeasured costs: Kokoro runtime; model download variance; R2 storage and operations beyond free allowances (not checked this session); Actions artifact storage (free plan 500 MB: 12 videos/day x about 7.7 MB x 14 days would be about 1.3 GB, hence 2-day retention, about 185 MB); Buffer plan limits; any overage price (not verified this session). Nothing here is expected to cost money if the plan is Free, but that is unverified.

## F. Remaining integration gaps (exact)
1. No job source: nothing yet writes the 130-150 word script and 7 scenes per video into `job.json`. Needs an owner decision (existing `producer_*` modules or manual).
2. `config/channels/` has no DAAS-LUXURY or DAAS-TECH file (no expected YouTube channel ID, no cadence): two of six channels cannot be configured yet.
3. Channel configs list 3 daily slots (`cadence_local`), the approved target is 2 per channel: a config decision.
4. No publish step is wired from a DELIVERED record to Buffer/YouTube; needs explicit approval and the Buffer media-ingestion check.
5. R2 public URL: DNS fails from both AI sandboxes; unknown whether it resolves from Buffer or a runner. First real delivery run will show it.
6. Claim-endpoint empty-queue contract (legacy renderer only).
7. Approval under shared GitHub identity is a recorded name, not authentication.
