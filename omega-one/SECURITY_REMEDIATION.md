# Security remediation (T09): owner steps

These are owner-only actions: they change credentials or repository security settings. Claude prepared them and does
not perform them. None of them costs money (secret scanning and push protection are free on public repositories).

## 1. Rotate the exposed Make webhook (about 3 minutes)
A Make webhook URL was committed to this public repository earlier. Anyone holding the URL can post to that scenario.
1. In Make, open the scenario that owns the webhook. **Not scenario 6980794, which stays untouched.**
   Open its Webhook module → **Copy address** to confirm it is the exposed one.
2. Webhooks → that hook → **Regenerate** (or create a new hook and attach it), then **Save** the scenario.
3. If a GitHub secret or variable holds the old URL, update it in Settings → Secrets and variables → Actions.
   The value must not appear in any committed file.
4. Tell Claude "webhook rotated". Claude then confirms no committed file or workflow still references the old URL.
   Git history keeps the old value, which is why rotating it, not deleting it, is the fix.

## 2. Turn on secret scanning and push protection (about 1 minute)
Settings → **Advanced Security** (also labelled "Code security") → enable:
- **Secret Protection** / Secret scanning
- **Push protection**

Effect: GitHub blocks future pushes that contain recognised credentials and alerts on any already in history.
After enabling, open Security → Secret scanning alerts and send Claude the alert titles, never the values.
Claude prepares a rotation plan for each.

## 3. Keep these settings as they are (already correct)
- Environment `omega-release` with you as the required reviewer: the human release gate.
- Repository variables only you can set: `OMEGA_RENDER_ENABLED`, `OMEGA_RENDER_MONTHLY_MINUTES`, `OMEGA_OPS_ENABLED`,
  `OMEGA_AUTO_EDITORIAL`, and `OMEGA_AUTO_REPLENISH` (recommended on).
- Workflows use `permissions: contents: read` by default, with write access only on ledger jobs.
- The GitHub spending limit for Actions is $0. The repository is public, so its minutes are free.

## 4. Ongoing (automatic)
`tests/test_secret_scan.py` fails CI if a committed file contains a credential-shaped string (Make and Zapier webhook
URLs, GitHub, Google, AWS, OpenAI and Anthropic keys, Slack tokens, private keys, literal bearer tokens). The Claude operator never writes secrets into the repository, the ledgers or Claude
Project docs.
