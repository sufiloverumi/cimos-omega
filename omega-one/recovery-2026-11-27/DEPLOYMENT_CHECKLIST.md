# Deployment checklist (owner review; nothing here has been merged or run)

## What merging this PR changes on `main`
1. Adds `.github/workflows/omega-pilot.yml`: **manual dispatch only**, no schedule/push/PR triggers. Not run until someone clicks Run workflow.
2. Modifies two **disabled** workflows (`hosted-renderer.yml`, `hosted-producer-renderer-v1.yml`). They remain `disabled_manually`; merging does not re-enable them. Do not enable them.
3. Adds `src/cimos_control/*` modules, tests, `omega-one/recovery-2026-11-27/*` docs/evidence. No existing production module's behavior is replaced.
4. Does **not** touch Make scenario 6980794, `config/channels`, or any secret.

## Before the first run
- [ ] Secrets present in repo (names only): `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `BUFFER_API_KEY`
- [ ] Actions plan/spend limit set so the $10 ceiling holds (budget cap in GitHub Billing; estimated ~8 billed minutes for one pilot; plan tier unverified)
- [ ] `preserve_artifacts.sh` run (7 artifacts, 3 expire 2026-12-09 ~10:45 PT)
- [ ] Confirm slots (accepted as staging target) and that the 8 Buffer drafts stay untouched
- [ ] Job: `jobs/FAC-20261128-001.json` (non-fixture, 2 sources) reviewed by a second reader

## Run order (see CLOUD_PILOT_RUNBOOK.md)
produce -> watch video -> deliver -> plan -> schedule (typed phrase) -> reconcile -> verify on YouTube.

## Rollback
Delete the workflow file (or disable it in the Actions tab); revert the merge commit. Ledger branch `omega-ledger` is separate and can be left or deleted.
