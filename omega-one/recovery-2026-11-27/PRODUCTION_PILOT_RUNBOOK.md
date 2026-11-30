# Production pilot runbook (one video, no live publishing by Claude)

Everything below runs on YOUR machine or an authorized runner. Nothing here is metered except step 6 (R2 write; Cloudflare R2 pricing/free tier NOT verified by me) and step 8 (Buffer; your plan).

## 0. Setup (once)
```
git fetch origin agent/claude/recovery-patches-20261127 && git checkout agent/claude/recovery-patches-20261127
export PYTHONPATH=src
pip install kokoro-onnx soundfile            # ~300 MB model files: kokoro-v1.0.onnx + voices-v1.0.bin (github.com/thewh1teagle/kokoro-onnx, release model-files-v1.1)
export CIMOS_KOKORO_MODEL_PATH=/path/kokoro-v1.0.onnx CIMOS_KOKORO_VOICES_PATH=/path/voices-v1.0.bin
python -c "from cimos_control import narrate; print(narrate.preflight() or 'KOKORO_READY')"
python -m pytest -q -p no:cacheprovider      # expect all green (baseline was 477)
python -c "from pathlib import Path; from cimos_control import channel_registry as c; print(c.validate_registry(c.load_registry(Path('omega-one/recovery-2026-11-27/channels/six_channel_registry.json'))) or 'REGISTRY_OK')"
```
## 1. Job from ChatGPT (real, not a fixture)
Give ChatGPT `tests/fixtures/jobs/<channel>.json` as the schema. It must return the same shape with `is_fixture` removed or false, real https sources with retrieval dates, a new `content_id`, 130-150 word script, 7 scenes.
```
python -m cimos_control.job_spec validate --job job.json --known known_ids.json     # exit 0 = acceptable; fixtures are rejected here
```
## 2. Produce (genuine Kokoro) - writes record.json with measured runtime/RSS
```
python -m cimos_control.produce_one produce --job job.json --out pilot1
```
Status HOLD_EDITORIAL_REVIEW means technical QA passed; it is NOT approval. Open `pilot1/video.mp4` and listen to the voice yourself.
## 3. Editorial approval (a named human, recorded)
```
python -m cimos_control.produce_one approve --record pilot1/record.json --human "YOUR NAME" --notes "watched full video, voice and facts OK"
```
## 4. Delivery dry run, then real upload (R2 secrets in env)
```
python -m cimos_control.produce_one deliver --record pilot1/record.json
python -m cimos_control.produce_one deliver --record pilot1/record.json --execute   # uploads, reads back through the public URL, compares sha256
```
Note: the old r2.dev host failed DNS from the AI sandbox; verify from your machine. If the public URL is unreachable the command fails closed and nothing is marked delivered.
## 5. Buffer: read-only discovery, then dry-run validation
```
export BUFFER_API_KEY=...
python -m cimos_control.buffer_publish reconcile --ledger ops/publish_ledger.json     # read-only
# save your Buffer channel list (id,name,displayName,service) as buffer_channels.json (discover_buffer_channels output)
python -m cimos_control.buffer_publish validate --record pilot1/record.json --ledger ops/publish_ledger.json --buffer-channels buffer_channels.json --buffer-channel-id <id>
```
Prints `DRY_RUN_OK` with the exact due time (next registry slot) or a list of refusal codes. No Buffer write happens.
## 6. Controlled schedule (YOU run this; Claude does not)
```
python -m cimos_control.buffer_publish schedule --record pilot1/record.json --ledger ops/publish_ledger.json --buffer-channels buffer_channels.json --buffer-channel-id <id> --due <ISO from step 5> --execute --confirm "SCHEDULE <content_id> <due>"
python -m cimos_control.buffer_publish reconcile --ledger ops/publish_ledger.json     # after the slot passes
```
Ambiguous outcome -> ledger QUARANTINED, never retried; only a named human releases it (`publish_ledger.release`).

## Measured offline (this sandbox, 2 cores, voice = synthetic 52 s tone, voice QA stubbed, six fixtures)
| step | seconds (range over 6) |
|---|---|
| render (7 scenes, veryfast) | 18.8 - 20.8 |
| final AV QA (fast) | 4.6 - 5.0 |
| wall total | 23.7 - 25.7 |
| cpu total | 41.6 - 45.2 |
Peak RSS: ~76 MB (python) / ~612 MB (largest ffmpeg child). Video size 6.9 - 8.8 MB. All six: ELIGIBLE_FOR_EDITORIAL_REVIEW. Raw: `offline_measurements_2026-11-27.json`.
## NOT measured (blocked here)
* Genuine Kokoro: model files absent, no package install, network off (preflight output above). Synthesis time for ~140 words and its RSS are unknown; expect it to add to wall time.
* R2 upload/readback, Buffer calls, Actions-minute cost of this path.
