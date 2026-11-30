# Cloud-only pilot: one Kokoro video, approved, delivered, scheduled
No personal computer needed: everything runs on GitHub-hosted runners, driven from github.com in any browser (a phone works). Superseded for the cloud path: `PRODUCTION_PILOT_RUNBOOK.md` (local alternative).

## One-time prerequisites (3 decisions only you can make)
1. **Register the workflow.** `cloud/pilot-one.workflow.yml` is deliberately outside `.github/workflows`. GitHub can only dispatch a workflow that exists on the default branch, so running it needs a reviewed PR/merge that adds it as `.github/workflows/omega-pilot.yml`. I have not done this. It does not run on any trigger except manual dispatch.
2. **Repo secrets** (Settings > Secrets > Actions): `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` (names already used by existing workflows; I cannot see whether they are set), and `BUFFER_API_KEY` (new; the key is a credential, enter it only in GitHub).
3. **Plan/cost check.** Estimate from measured pieces: ~25 s render+QA plus Kokoro synthesis (unmeasured) plus ~1 min install/model download, about 3-5 billed minutes for `produce`, ~1 minute each for the other phases. Roughly 8 minutes for the whole pilot, against an Actions plan I cannot see. Public vs private repo billing differs.

## Run (each step is one "Run workflow" click; Actions tab > OMEGA Pilot)
1. **Job.** Ask ChatGPT for the job JSON in the schema of `tests/fixtures/jobs/<channel>.json` (real sources, new content_id, `is_fixture` false). Fixtures are rejected.
2. **phase = produce**, paste the JSON into `job_json`. It validates the job, fails fast if Kokoro is not ready, then narrates, renders, runs technical QA. The run summary shows the measured seconds and memory. Download artifact `produced-<run id>` and watch/listen to the video (this is the human quality gate; QA pass only means "eligible for review").
3. **phase = deliver**: `produce_run_id`, your name, notes of what you reviewed. Records approval, uploads to R2, reads the bytes back through the public URL and compares sha256. Fails closed if the URL does not serve identical bytes. Output: artifact `delivered-<run id>`.
4. **phase = plan**: `deliver_run_id`. Read-only. Checks approval, delivery hash, the Buffer destination (YouTube service, name matches this channel and no other), slot, ledger. The run summary prints `due_utc` and the exact `confirm` phrase.
5. **phase = schedule**: `deliver_run_id`, `due_utc`, `confirm` (paste both from step 4). The ledger INTENT is pushed to branch `omega-ledger` before the Buffer call. Then Buffer `createPost` with `customScheduled` + `dueAt`, then a read-back of id, channel, dueAt, text. Any ambiguity quarantines the item and nothing retries it.
6. **phase = reconcile** after the slot passes: read-only lookups; SENT with a link becomes CONFIRMED.

## Safeguards (tested)
* Fixture content can never be produced, delivered or scheduled.
* A second scheduling attempt for the same content or the same video bytes is refused by the ledger.
* Ledger = a git branch; two concurrent runs cannot both win (non-fast-forward push is rejected; tested against a real local remote).
* `produce` has no secrets; R2 secrets only in `deliver`; Buffer key only in plan/schedule/reconcile; only schedule/reconcile can write contents, and the script pushes only `omega-ledger`.
* The 8 existing drafts are seeded in the ledger and are not touched by this workflow.

## Still unmeasured / unverified
Kokoro synthesis time and memory for ~140 words; R2 write and read-back from a runner; the Buffer response to `customScheduled` with a YouTube video asset (documented, never run by me); whether the `r2.dev` public URL serves from runners. The first real run is the measurement.
