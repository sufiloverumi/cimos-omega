# Direct YouTube uploads: one-time owner authorization (about 15 minutes, browser only)

Adds upload permission for the six channels, so publishing no longer depends on Buffer or Zapier. It uses the same Google app
(Client ID and secret) that already works for Analytics. Nothing existing changes, and it costs $0.

**What it grants:** upload videos (`youtube.upload`) and read your channel (`youtube.readonly`). It cannot delete or edit videos.
Revoke any time at https://myaccount.google.com/permissions.

**Never paste a token into a chat.** It goes only into the GitHub secret box.

## 1. Check the Google app (once)
In https://console.cloud.google.com, open the project used for Analytics:
- **Google Auth Platform → Audience**: Publishing status must be **In production**. In Testing, logins expire after 7 days.
- **APIs & Services → Library**: **YouTube Data API v3** is enabled.

## 2. One login per channel (Facts first)
1. Open https://developers.google.com/oauthplayground, click the gear, tick **Use your own OAuth credentials**, and paste the
   Analytics Client ID and Client secret (Google Cloud → APIs & Services → Credentials).
2. In "Step 1", paste this line in the scopes box and click **Authorize APIs**:
   `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly`
3. Choose the Google account, then **the channel you are authorizing**. If Google warns that the app is unverified: Advanced →
   continue. Tick both permissions and allow.
4. In "Step 2", click **Exchange authorization code for tokens** and copy the **Refresh token** (it starts with `1//`).
5. Open https://github.com/sufiloverumi/cimos-omega/settings/secrets/actions/new and save it under that channel's name:

| Channel | Secret name |
|---|---|
| DAAS-Facts | `YT_UPLOAD_REFRESH_DAAS_FACTS` |
| The Money Systems | `YT_UPLOAD_REFRESH_MONEY_SYSTEMS` |
| DAAS-Business | `YT_UPLOAD_REFRESH_DAAS_BUSINESS` |
| DAAS-Tech | `YT_UPLOAD_REFRESH_DAAS_TECH` |
| DAAS-Luxury | `YT_UPLOAD_REFRESH_DAAS_LUXURY` |
| DAAS-Finance | `YT_UPLOAD_REFRESH_DAAS_FINANCE` |

## 3. Check it
**Actions → OMEGA Direct YouTube → Run workflow**, with "Upload and schedule" unticked. It only reads. Each channel shows:
- `TESTING`: the login works and belongs to that channel. `NOT_AUTHORIZED`: the secret is missing.
- `WRONG_CHANNEL`: another channel was selected in step 2.3. `UPLOAD_PERMISSION_MISSING`: a box was not ticked.
- `LOGIN_REJECTED invalid_grant`: not a refresh token, or the app is still in Testing. `LOGIN_REJECTED invalid_client`: wrong Client ID or secret.

## What happens next (automatic)
The next run uploads **one** approved video per authorized channel as **private** with a publish time, and reads it back. That
channel gets nothing more until YouTube shows that video public. After that the channel is `LIVE`: one video a day, booked
up to 7 days ahead. Off switch: `"enabled": false` in `config/omega_direct_v1.json`.

## Limits (Google documentation, read 2026-12-30)
- 100 uploads per project per day, in their own quota; other calls have 10,000 units. The target is at most 12 a day.
- Since 2026-11-02, uploads from unaudited projects are no longer forced to private.
- YouTube also limits uploads per channel per day and does not publish the number (a WITHIN channel hit it on 2026-12-30). A refused
  upload creates nothing; the video stays free for a later run.
