# YouTube Analytics: one-time owner authorization (about 20 minutes, browser only)

**Why:** the public feed cannot show the metrics that decide Shorts growth and YPP: percentage viewed (retention),
watch time, subscribers gained per video, and anything older than the feed's 15 newest videos. Every stored YouTube
refresh token was rejected (`invalid_grant`, `ops/youtube_auth_audit.json`, 2026-09-21). The usual cause is a Google
OAuth app left in **Testing** status, whose refresh tokens expire after 7 days.

**What it grants:** read-only access (`yt-analytics.readonly`, `youtube.readonly`). No upload, edit or delete
permission. Collection runs in `.github/workflows/omega-analytics.yml` and writes only
`omega-ledger/youtube_analytics.json`. Revoke at any time at https://myaccount.google.com/permissions.

**Cost:** $0. Both APIs are free within default quotas, and collection is 6 small reports per day.

## Steps

### A. Google Cloud (once; use the existing CIMOS project)
1. https://console.cloud.google.com/apis/library: enable **YouTube Analytics API** and **YouTube Data API v3**.
2. **APIs & Services → OAuth consent screen** (Google Auth Platform → Audience): set **Publishing status: In
   production**. This stops the 7-day token expiry. Google may show an "unverified app" notice; that is expected for
   personal use of your own channels.
3. **Credentials → Create credentials → OAuth client ID → Web application**, named `CIMOS analytics`.
   - Authorized redirect URI: `https://developers.google.com/oauthplayground`
   - Copy the **Client ID** and **Client secret**.

### B. One refresh token per channel (repeat 6 times, about 2 minutes each)
1. Open https://developers.google.com/oauthplayground. Click the gear icon (top right), tick **Use your own OAuth
   credentials**, and paste the Client ID and secret from A3.
2. In "Step 1", type these two scopes into the box (space-separated), then click **Authorize APIs**:
   `https://www.googleapis.com/auth/yt-analytics.readonly https://www.googleapis.com/auth/youtube.readonly`
3. Sign in and **choose the channel** (brand account) you are authorizing. On the unverified notice, choose
   Advanced → continue, then Allow.
4. "Step 2": **Exchange authorization code for tokens**. Copy the **Refresh token**.
5. Repeat for each channel. Each token must be issued while that channel is selected. The collector checks each
   token's channel id and refuses a mismatch (`WRONG_CHANNEL`).

### C. GitHub secrets (Settings → Secrets and variables → Actions → New repository secret)
| Secret | Value |
|---|---|
| `YT_ANALYTICS_CLIENT_ID` | Client ID from A3 |
| `YT_ANALYTICS_CLIENT_SECRET` | Client secret from A3 |
| `YT_ANALYTICS_REFRESH_DAAS_LUXURY` | refresh token issued for DAAS-Luxury |
| `YT_ANALYTICS_REFRESH_DAAS_TECH` | … DAAS-Tech |
| `YT_ANALYTICS_REFRESH_DAAS_FINANCE` | … DAAS-Finance |
| `YT_ANALYTICS_REFRESH_DAAS_BUSINESS` | … DAAS-Business |
| `YT_ANALYTICS_REFRESH_MONEY_SYSTEMS` | … The Money Systems |
| `YT_ANALYTICS_REFRESH_DAAS_FACTS` | … DAAS-Facts |

These names are new and separate from the old upload secrets (`YT_CLIENT_ID`, `YT_REFRESH_*`), so nothing that exists
changes.

### D. Verify (no action needed)
The scheduled operations run files `ops/analytics-requests/A-<date>-<nnn>.json` daily. You can also open
**Actions → OMEGA Analytics (read-only) → Run workflow**. In `youtube_analytics.json` on the `omega-ledger` branch,
each channel should show `"status": "OK"`. Other statuses:
- `NOT_AUTHORIZED`: secret missing.
- `AUTH_EXPIRED`: the token was revoked, or the app was still in Testing.
- `SCOPE_MISSING`: a scope was not ticked.
- `WRONG_CHANNEL`: the token was issued for another channel.

Each status is limited to its own channel; the others keep working.

Once data flows, the growth report adds percentage viewed and subscribers gained per experiment arm. E4 and topic
selection then optimize for retention and subscribers, not raw views.

## E. Public comment monitoring: an API key, no OAuth (5 minutes)

This is a separate, least-privilege credential (owner-approved review, 2026-12-03). It can only read public data. The
collector job that uses it sees no OAuth token, and the analytics job never sees the key.

1. Google Cloud → APIs & Services → **Credentials → Create credentials → API key**.
2. **Edit the key → API restrictions → Restrict key → YouTube Data API v3** only, then save.
3. GitHub secret `YOUTUBE_API_KEY` = that key.

The `comments` job in `omega-analytics.yml` then reads public comment threads on the pilot channels' videos into
`omega-ledger/comments_inbox.json` (about 3 quota units a channel a day). Reply drafts are prepared from it.

**Comment write access is deliberately not part of this setup.** Posting replies needs a separate `youtube.force-ssl`
authorization. That is requested only when the owner explicitly authorizes automated replies; there is no automatic
switch-over after any number of days.
