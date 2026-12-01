# Make webhook exposure: rotation procedure (P0 security)

Status: **OPEN, owner/ChatGPT action required.** Claude has no Make access and has not touched Make.

## What was exposed

| Item | Detail |
|---|---|
| Secret | A Make custom-webhook URL on `hook.us2.make.com`, path beginning `4qv4vx…` and ending `…uug` |
| Where | `.github/workflows/project2-v3-render.yml`, `FALLBACK_URL`, added in commit `1760a75` (2026-08-31), removed in `d46d063` (2026-09-14) |
| Why it matters now | The repository is public, so the URL is readable in git history by anyone. A Make webhook URL is a bearer credential: whoever has it can trigger the scenario behind it with arbitrary payloads. |
| Current tree | Clean. `tests/test_secret_scan.py` scans every tracked file and fails CI if a Make/Zapier hook, cloud key, GitHub token, `sk-`/`sk-ant-` key, Slack token, Google key or private key is committed again. |

Removing it from history (force-push rewrite) is **not** recommended: forks, clones and caches already have it, and a rewrite would break every open PR and ledger reference. Rotation is the fix.

## Rotation steps (Make UI, about 5 minutes)

Scenario 6980794 is protected and must not be modified. If the exposed hook turns out to belong to 6980794, **stop and escalate to the owner** instead of rotating it.

1. **Identify** — Make → Webhooks. Find the hook whose address starts with `4qv4vx` and ends with `uug`. Record its name and the scenario ID it feeds.
2. **Decide** — If no active scenario uses it, delete the hook. Done; go to step 6.
3. **Create a replacement** — In the scenario that uses it, add a new Custom webhook trigger and copy the new URL. Do not paste it into chat, issues, commits or docs.
4. **Store it only as a secret** — GitHub → Settings → Secrets and variables → Actions → New repository secret, for example `MAKE_PROJECT2_WEBHOOK_URL`. No workflow currently reads it, so nothing breaks.
5. **Retire the old hook** — Delete the old webhook in Make, or detach it and turn on IP restrictions if deleting is impossible.
6. **Verify invalidation** — From any machine, `curl -s -o /dev/null -w "%{http_code}" -X POST <old URL>` should no longer return `200` with `Accepted`. Record the actual status code, response body and time in the decision log.
7. **Check the scenario history** — Make → the scenario → History. Look for executions between 2026-08-31 and today that you did not trigger. Report any.

## Also check

- **Drive sharing:** two Drive file IDs appear in `ops/project2*` files. File IDs are not credentials, but if those files are shared as "Anyone with the link", they are readable by anyone. Set them to restricted unless public access is intended.
- **Owner email:** one media-repair JSON contains the owner's email address. It is low risk; remove it in a later clean-up PR only if the owner wants it gone.

## Free GitHub protections to switch on (owner, 1 minute)

Settings → Code security → enable **Secret scanning** and **Push protection**. Both are free for public repositories. Push protection blocks a push that contains a recognised provider secret before it lands; the repo test above is the second line of defence for patterns GitHub does not know, such as Make hooks.
