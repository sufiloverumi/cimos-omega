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

## Update 2026-12-03: the touch did not restore schedules
- The owner's direct commits (06c06bd, f23bc4e) are the last commits on all three files, but no `schedule` run followed:
  00:17 and 03:17 UTC ops slots and the 01:41 UTC render slot all passed without one.
- Every push-triggered run shows `sufiloverumi` as actor, including Claude's pushes, which also weakens the actor
  hypothesis. Ruled out: default branch (`main`), visibility (public), workflow state (active), repository activity
  (commits today), YAML validity, last cron editor (owner).
- Conclusion: a GitHub-side scheduler problem for this repository. **Owner action:** open a ticket at
  https://support.github.com/contact with the text below.
- Fallback in place: Claude scheduled task "OMEGA ONE ops heartbeat (every 3 h)" pushes a reconcile request only
  when no ops run happened in the last 150 minutes, so it does nothing once schedules work.

### Support ticket text (copy as is)
> Repository sufiloverumi/cimos-omega (public, default branch main). Scheduled workflows never trigger: no
> `schedule` event run since 2026-09-28. Affected: .github/workflows/omega-ops-requests.yml (`17 */3 * * *`),
> omega-render-requests.yml (`41 1,13 * * *`), omega-preserve.yml (`23 15 * * *`). The workflows are active,
> push-triggered runs of the same workflows succeed, the repository has daily commits, and I committed directly to
> all three files on 2026-12-02 (06c06bd, f23bc4e). Missed since then, for example: 2026-12-03 00:17 UTC and
> 03:17 UTC (ops) and 01:41 UTC (render). Please check whether scheduled events are suppressed for this
> repository or account.
