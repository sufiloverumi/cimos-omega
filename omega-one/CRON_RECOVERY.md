# GitHub cron recovery (T02)

## Finding (2026-12-02)
- No `schedule` event has run in this repository since 2026-09-28. The three active OMEGA workflows with schedules
  (`omega-ops-requests`, `omega-preserve`, `omega-render-requests`) have **never** fired on schedule.
- Re-registering them (disable → enable via API, 17:35 UTC) changed nothing: the 18:17 UTC ops cron did not fire.
- The workflows that did fire on schedule until 2026-09-28 were last committed by `sufiloverumi`.
  Every OMEGA workflow file was last committed by the GitHub account **`claude`** (commit author `noreply@anthropic.com`,
  for example e57f41c and 83eeef8), which is not a collaborator on this repository.
- GitHub runs a scheduled workflow as the user who last modified its cron, so a cron last changed by a non-collaborator
  is skipped without any error. This is the most likely root cause; the fix below tests it directly.

- Caveat: GitHub had an open "Webhooks and Actions" incident from 2026-12-02 16:26 UTC (Actions major outage),
  which alone explains the missed 18:17 UTC run and the delayed push runs after 18:40 UTC. It does not explain zero schedule
  runs since the OMEGA workflows were added, so the fix below still applies.

## Fix (owner, about 2 minutes, one commit, no settings changed)
1. Open https://github.dev/sufiloverumi/cimos-omega (or press `.` on the repository page).
2. In each of these three files, add a space at the end of the `# ...` comment on the `- cron:` line:
   - `.github/workflows/omega-ops-requests.yml`
   - `.github/workflows/omega-render-requests.yml`
   - `.github/workflows/omega-preserve.yml`
3. Source Control → message `cron: owner touch` → **Commit & Push** to `main`.

The commit is yours, so the schedules run as `sufiloverumi`. Nothing else changes.

## Verification (automatic)
The ops schedule is `17 */3 * * *`, so a `schedule` run should appear within 3 hours of the touch:
`GET /repos/sufiloverumi/cimos-omega/actions/runs?event=schedule`. The Claude operator checks this twice daily and marks
T02 done at the first verified schedule run.

## Standing rule
Any later commit by Claude that changes one of these three workflow files makes `claude` the last modifier again and
silently stops its schedule. After any such merge, the operator re-raises this touch as an owner action. Until a
schedule run is verified, the heartbeat fallback stays on: when no schedule run has happened for 14 h, the operator
pushes `ops/ops-requests/O-<date>-NNN-heartbeat.json`. That was proven on 2026-12-02 by run 46940443265, which
verified the first YouTube ID.
