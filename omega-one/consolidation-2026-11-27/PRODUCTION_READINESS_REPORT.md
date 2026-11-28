# OMEGA ONE — Consolidated production-readiness report

Date: 2026-11-27 (PT) · Author: Claude · Labels: VERIFIED = checked in this session with tool evidence; HISTORICAL = earlier
report, not re-checked; UNKNOWN = not measurable from here.

**Bottom line:** the code is ready for owner review and the first genuine pilot. Nothing is merged, deployed, enabled or scheduled.
Verified publications: **0**. Remaining blockers are approvals, secrets and budget evidence, not engineering.
**Engineering is frozen again** except for defects found in real production.

---

## 1. Branches and commits (VERIFIED via `git ls-remote` and REST)

| Branch | Head | Parent | Tests at head |
|---|---|---|---|
| `main` | `60a6daf` | — | — |
| `agent/claude/recovery-patches-20261127` (**PR #105**, open, draft, `mergeable_state: clean`, **0 CI check runs**) | `d9c7a20` | `main` | HISTORICAL 584 |
| `agent/claude/duration-exception-20261127` | `5333185` | `d9c7a20` | HISTORICAL 591 |
| `agent/claude/optimization-20261127` | `83c7c6c` | `5333185` | **VERIFIED 610 passed** (5m17s) |
| `agent/claude/consolidation-20261127` (new) | `75c3089` + this report | `83c7c6c` | **VERIFIED 642 passed** (5m49s) |

The four Claude branches form a **strict linear stack** with no divergence, so integrating them has **zero merge conflicts**.
PR #105 is untouched and preserved.

## 2. Deployment-readiness review of PR #105 and the stack

**Static analysis (VERIFIED):** ruff 0.16.9 with the real-bug classes (F821 undefined name, F811, F823, E9, PLE, B006/B008/B023/B904)
on all 42 Python files the stack changes: **0 findings in source**. Three unused-variable findings are in tests only. The star-import
findings (`orchestrator.py`, `sqlite_repository.py`) are pre-existing on `main` and outside this stack. `compileall`: OK.
Pyflakes is not installed; ruff's F-rules are its superset.

**Manual inspection of the deployment surface:**

| Area | Finding | Status |
|---|---|---|
| `omega-pilot.yml` triggers | `workflow_dispatch` only; inert until it's on the default branch | OK |
| Input handling | every `inputs.*` is passed via `env:`, never interpolated into `run:`, so there is no script injection | OK |
| Permissions | `contents: read` default; `contents: write` only on schedule/reconcile, and the ledger script pushes only to `omega-ledger` | OK |
| Concurrency | `group: omega-pilot, cancel-in-progress: false` | OK |
| Header comment said "NOT REGISTERED (outside .github/workflows)" while the file is in `.github/workflows` | misleading | **FIXED** in 75c3089 |
| Kokoro model downloaded from a third-party release with no hash check | supply-chain | **FIXED (partially):** hashes are recorded every run and enforced once repo vars `KOKORO_ONNX_SHA256`/`KOKORO_VOICES_SHA256` are set from the first genuine run |
| `kokoro-onnx` pip install unpinned | supply-chain/regression | **OPEN (minor):** versions now recorded in the step summary; pin after the first good run |
| Produce artifact `retention-days: 2` | if the editor reviews after 48 h, `deliver` cannot download it | **OPEN (procedural):** review within 48 h or re-run produce |
| `hosted-renderer.yml`, `hosted-producer-renderer-v1.yml` modified | both **VERIFIED `disabled_manually`** via REST; merging does not enable them | OK |
| Publish ledger | INTENT durable before the provider call; ambiguity → QUARANTINED; only a named human releases | OK |
| Credential rejection | **DEFECT** (see §3.1) | **FIXED** |
| Duration exception | **VERIFIED inert by data:** `approved_by`/`approved_at` empty and enforced in `av_checks.py:52` | OK |

**Verdict:** the stack is deployment-ready for the **manual pilot only**, once the gates in §5 are met. It is not ready for scheduled operation.

## 3. Engineering completed this session (commit 75c3089)

### 3.1 Credential-rejection logic (brief item 9): defect fixed
*Before:* `schedule()` released publishing intent whenever the regex `BUFFER_HTTP_ERROR status=(401|403)` matched **anywhere** in the
exception text (including a quoted response body). A 403 can be returned for authorization, plan, WAF or edge reasons, so it does not
prove that no post exists.
*After:* intent is released only for an HTTP **401** matched at the **start** of the transport's own message. 403, GraphQL-level auth
errors, a "401" that appears only in a body, and any other status all **QUARANTINE**, with `credential_problem: true` and a named-human
release path. Nine tests cover these cases, including release after a 401 allowing a corrected retry and a quarantined 403 blocking a duplicate.

### 3.2 Audio QA gate (item 4): new
`audio_qa.py` uses one decode and 20 ms frame energies to measure leading silence, trailing silence, speech ratio, longest internal gap,
gaps over 1 s, and a noise-floor SNR (clarity proxy). It is wired into `run_checks`: **FAIL → `FAIL_AUDIO_QA`**, which also overrides the
duration-exception verdict. WARN is shown to the reviewer.
A design defect was found and fixed during testing: a constant noise or music bed was being counted as speech (ratio 1.0, SNR 79 dB).
The threshold is now held ≥ 6 dB above the quietest 10% of frames. Measured on synthetic narration: clean → PASS (SNR 82 dB), hiss at
−50 dBFS → PASS, at −40 dBFS → WARN (22 dB), at −27 dBFS → FAIL (11 dB).
Thresholds are **PROPOSED** and must be tuned on real approved and rejected files. The gate measures energy, not intelligibility, so a
listening review remains mandatory.

### 3.3 Batch failure isolation (item 3): new
`batch_runner.py` sits on the existing durable controller:
- per-item checkpoints and FIFO order, with completed items and steps skipped on resume;
- **one** retry, only for a transient error on a read-only step;
- mutating steps are never retried; on resume the controller quarantines them;
- per-step circuit breaker: two failures open it, the remaining items are DEFERRED rather than failed, and the next batch probes once (half-open);
- lease-held items are skipped, not failed; FAILED items return only through a named-human release.

Ten tests.

### 3.4 Content-quality validation (item 5): new
`content_qa.py` is a deterministic pre-narration lint covering word count, hook length, an open loop in the first three sentences,
caption readability, scene/visual relevance, unhedged absolutes, sourcing (primary vs popular), retrieval dates, CTA, AI disclosure,
tags and title length. It does not judge truth or originality; those stay with the human reviewer. Five tests.

### 3.5 Fixtures
Five test helpers used a constant sine as "narration", which correctly fails an energy-based gate. They now use a speech-like on/off
envelope, so the gate stays fail-closed.

## 4. Genuine pilot FAC-20261128-001: review (item 6)

`content_qa` on the v1 job (VERIFIED): **WARN**. 144 words; hook 15 words; open loop present; longest sentence 22 words.

| Finding | Severity | Action |
|---|---|---|
| **Visuals unrelated to topic: 0/7 scenes.** The renderer draws procedural abstract shapes chosen by keywords; the intents ("city skyline building", "workflow task queue") select finance/tech templates. No honey, bees or tombs appear. | **High** (QUALITY360 visual 15 pts; retention) | Owner decision: run the pilot as a **pipeline validation** with abstract, caption-led visuals, or wait for topic art (new work, out of freeze scope) |
| Sources are two popular-science articles | Medium | v2 adds three peer-reviewed reviews (PMC9359632, PMC9312033, PubMed 22095907) |
| "bees add glucose oxidase, which helps produce … hydrogen peroxide inside the honey" | Medium (precision) | Literature: H₂O₂ is generated when honey takes on water. v2: "When honey takes on a little water, that enzyme releases tiny amounts of hydrogen peroxide." |
| "most bacteria cannot grow without moisture" | Low | v2 uses the documented mechanism, osmotic drying ("sugar pulls moisture out of bacteria") |
| Only 2 tags | Low | v2: 6 tags |
| No human script review recorded | Gate | Required before produce |

**Proposed v2:** `jobs/FAC-20261128-001.v2.PROPOSED.json`. The original is untouched. 141 words, longest sentence 15 words, passes
`job_spec validate`, **unreviewed**. Remaining lint warnings: visuals (above) and the missing human review.

## 5. FIFO, draft adoption, duplicate prevention, ambiguous recovery (item 7)
VERIFIED by reading the code and running the tests (all green):
- `fifo_plan` orders by `(created_at, content_id)`; each channel goes into its earliest free registry slot ≥ 15 min ahead. One channel's problem never blocks another, and missed slots are never back-filled.
- Duplicate guards, checked twice (at `validate` and at `ledger.begin`): same content key; same media SHA-256 on any channel; recovered file name matching a seeded Buffer draft (`BUFFER_DRAFT_ALREADY_EXISTS_FOR_FILE`); slot already taken.
- Ambiguity (timeout, 5xx, missing post id, read-back mismatch, interrupted run): QUARANTINED, never auto-resubmitted. `reconcile` converts orphan INTENT into QUARANTINED.
- Note: `fifo_plan` skips a key that exists even when it is RELEASED, while `validate` allows RELEASED. This is conservative (fail-closed); a released item re-enters through a direct `schedule`. No change made.
- DST: the DAAS-Facts 01:00 slot is ambiguous on the fall-back night (first Sunday of November); `zoneinfo` deterministically picks the first (PDT) occurrence. Next occurrence is 2027-11-07.

## 6. Remaining critical defects and blockers

| # | Item | Type | Owner |
|---|---|---|---|
| B1 | **Artifacts: PARTIAL (reported by ChatGPT 2026-11-27, not independently verified by Claude).** The 3 urgent artifacts (`10167877264`, `10168018290`, `10168043419`, expiring 2026-12-09 18:45 UTC) were downloaded, ZIP-checked and SHA-256 hashed. Pending: a permanent Drive copy, the 4 remaining artifacts (expiring 2026-12-13), and the hashes recorded in `artifact_inventory.json`. Claude's own download is blocked by the session allowlist (blob storage). | P0 (partial) | ChatGPT |
| B2 | Budget remaining: **UNKNOWN** (GitHub Billing not readable here) | gate | owner |
| B3 | Secret presence (names only): `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `BUFFER_API_KEY`: **UNKNOWN** | gate | owner/ChatGPT |
| B4 | Human script review of the pilot (v1 or v2) | gate | named human |
| B5 | Visual relevance of the pilot (§4) | quality decision | owner |
| B6 | The seven recovered videos have **not been run through the new audio gate**; files are in Drive, not here | validation | ChatGPT (attach files) |
| B7 | Repaired LLC file: integrity and AV evidence still HISTORICAL | validation | ChatGPT |
| B8 | 0 CI runs on PR #105 / the stack; all test evidence is from this session's local runs | validation | independent reviewer |

## 7. Independent validation requirements (not self-approved)
1. A second reviewer (human, or ChatGPT with its own checkout) re-runs `python -m pytest -q` on `75c3089` or later and confirms 642 passed.
2. A second reader reviews the diff `60a6daf..consolidation`, focusing on `buffer_publish.py`, `audio_qa.py`, `batch_runner.py` and `omega-pilot.yml`.
3. A named human signs the fact-check and the script.
4. A named human watches and listens to the produced pilot before `deliver`.
5. The owner signs the duration exception (if wanted) in a reviewed commit, and also adds the repaired LLC file's own digest (§10).

## 8. Deployment sequence (requires owner authorization at each ★)
1. ★ Owner chooses the integration route (recommended): open **one PR `agent/claude/consolidation-20261127 → main`**, mark PR #105 *superseded* (keep it open until the new PR merges, then close it). Because the stack is linear, the tip PR contains every reviewed commit. Merge with a **merge commit** (not squash) so a single `git revert -m 1` rolls everything back.
   *Alternative:* merge #105 first, then three follow-up PRs. Same result, four review cycles.
2. Independent validation (§7, items 1–2) on that PR.
3. ★ Set the GitHub spending limit so the $10 ceiling holds; confirm secret names (B3).
4. ★ Merge. Verify `omega-pilot.yml` appears as `active` with dispatch-only triggers, and the two hosted workflows remain `disabled_manually`.
5. Proceed to the pilot (§11). No schedule or recurring workflow is added at this stage.

## 9. Rollback procedure
| Situation | Action | Effect |
|---|---|---|
| Problem before any pilot run | Actions tab → OMEGA Pilot → **Disable workflow** | immediate, no code change |
| Code regression after merge | `git revert -m 1 <merge-sha>` in a PR | restores `60a6daf` behaviour; history kept |
| Bad ledger state | ledger lives only on branch `omega-ledger` (does not exist yet); never auto-deleted. Restore a prior commit of that branch | publish history recoverable |
| Scheduled post must not go out | delete or unschedule the post in Buffer, then run `reconcile` (marks QUARANTINED), then a named human releases | no duplicate on retry |
| Media | originals are never modified (adopt copies; R2 is write-new plus read-back) | nothing to restore |
Not touched by any step: Make scenario 6980794, the 8 existing Buffer drafts, `config/channels`.

## 10. Checksum-safe authorization for the repaired LLC video
The exception binds each file by MD5 (`policy/duration_exception_62s.json`), so a repaired file automatically fails closed. To authorize it:
add a **new** `applies_to` entry (keep the original entry) with filename `001_llc_vs_s_corp_v2_repaired.mp4`, its MD5 **and SHA-256** computed from
the final bytes, the repair note, and owner `approved_by` and `approved_at` in a reviewed commit. Then run `run_checks` on exactly those bytes. Any
re-encode changes the digest and requires a new entry.

## 11. First live pilot execution plan
| Step | Who | Evidence required | Cost |
|---|---|---|---|
| 0. Preserve artifacts (B1) | ChatGPT/owner | 7 zips + SHA-256 in recorded location | 0 |
| 1. Choose v1 or v2 job; named script and fact sign-off | owner | signed FACT_CHECK | 0 |
| 2. Merge per §8 | owner | merge SHA | 0 |
| 3. Dispatch `produce` with the job JSON | owner/ChatGPT | run id; step summary with metrics, Kokoro hashes, QA and `audio_qa` | ~5–8 billed min (HISTORICAL estimate; public repo minutes free, private plan UNKNOWN) |
| 4. Watch and listen within **48 h** | named human | approval notes | 0 |
| 5. `deliver` | owner | R2 SHA-256 read-back match | ~1 min |
| 6. `plan` (read-only Buffer) | owner | printed `due_utc` and confirm phrase; DAAS-Facts slots 01:00/13:00 PT | ~1 min |
| 7. `schedule` with the exact phrase | owner | `SCHEDULED_VERIFIED` with post id; ledger on `omega-ledger` | ~1 min |
| 8. After the slot: `reconcile` | ChatGPT/owner | CONFIRMED with `externalLink` | ~1 min |
| 9. Open the YouTube link and record the video ID | ChatGPT | **EXTERNALLY VERIFIED** | 0 |
| 10. Record actual minutes, cost and defects | ChatGPT | ledger entry | 0 |
Stop rule: any QUARANTINED or FAIL result stops the pilot; no re-dispatch without reading the evidence.

## 12. Operational permissions required
- Owner: merge rights; GitHub Billing spending limit; confirm 4 secret names; repo variables for the Kokoro hashes after step 3.
- Named editorial human: script, fact-check and video approval.
- ChatGPT: Drive access (seven files and the repaired LLC file), artifact download, Buffer UI read-only check of the 8 drafts.
- Claude: none new. This session cannot read Buffer, Drive, Billing or artifact blobs.

## 13. Actions required from ChatGPT (smallest set)
1. **Before 2026-12-09 10:45 PT:** download the 7 artifacts (IDs in `artifact_inventory.json`; three expire first) and store them in Drive with SHA-256.
2. Confirm the 4 secret names exist (names only).
3. Attach the seven Drive videos and the repaired LLC file to a Claude session so `run_checks` (now including audio QA) runs on the real bytes.
4. Report month-to-date GitHub Actions minutes and storage to establish the remaining budget.

## 14. Engineering freeze
Frozen at `agent/claude/consolidation-20261127`. Further changes only for defects observed in a real pilot or production run.
Runbook for later phases: `AUTONOMOUS_OPS_RUNBOOK.md` (prepared, not active).
