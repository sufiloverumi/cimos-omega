# Review of the three staged patches, minimum deployment and rollback

## Review result
| Patch | What it changes | Risk | Tests | Verdict |
|---|---|---|---|---|
| 0001 claim fix | Legacy renderer claim step runs `render_claim`; 404, non-JSON, bad JSON, 401/403 fail. 204/`{}`/`{"job":null}` = empty. | Low; 404 stays fail-closed as directed. Note `{}` counts as empty (same leniency as before for an empty body); tighten once the contract is known. | 13 | Accept for staging |
| 0002 planner | New pure module, wired nowhere | None at runtime | 23 | Accept |
| 0003 producer v1 | Claim must be persisted; `git commit` failures not swallowed; R2 bytes compared by sha256 | Low. `RUNNER_TEMP` is a standard Actions variable. A run now fails loudly where it used to continue silently, which is intended. | 4 + shell logic run locally | Accept |
Branch tests now: 412 passed (365 on main + 47). Both patched workflows are `disabled_manually`; patches do not enable them.

## Important scope point
None of the patches is on the critical path to delivering the seven videos. Recovery needs retrieval, verification and one approved publishing route. Deploy the patches only to stop two known defects in dormant workflows.

## Minimum deployment sequence (all human-approved, no enablement)
1. Independent test: on a clean checkout of the branch run `python3 -m pytest -q -p no:cacheprovider`; expect `412 passed`.
2. Open a PR from `agent/claude/recovery-patches-20261127` to `main` (not opened yet; needs your go-ahead). CI workflows are disabled, so no Actions minutes are used. Confirm `files changed` = 21: 2 workflow files, 3 new src modules (render_claim, recovery_manifest, media_verify), 4 new test files, and the `omega-one/recovery-2026-11-27/` folder; no other path.
3. Merge with a **merge commit** (not squash) so one revert undoes it.
4. Verify: `gh api repos/sufiloverumi/cimos-omega/actions/workflows --jq '[.workflows[]|select(.state=="active")]|length'` still returns `3`, and the run total does not increase.
5. Do not enable `hosted-renderer.yml` or `hosted-producer-renderer-v1.yml`. Enabling is a separate decision after the claim contract is verified.

## Rollback
- Before merge: delete the branch (`git push origin --delete agent/claude/recovery-patches-20261127`).
- After merge: `git revert -m 1 <merge-commit>` through a PR; or restore the two workflow files from `60a6daf` (`git checkout 60a6daf -- .github/workflows/hosted-renderer.yml .github/workflows/hosted-producer-renderer-v1.yml`).
- Residual state after rollback: none; the patches add no data and enable nothing.
