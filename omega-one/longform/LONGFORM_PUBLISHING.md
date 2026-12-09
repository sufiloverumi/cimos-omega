# Long-form publishing route: PREPARED, NOT ENABLED (owner approval required)

Code: `src/cimos_control/longform_publish.py` · tests: `tests/test_longform_publish.py` · state 2026-12-08

## 1. Can Buffer carry long-form under the current plan? No.
Checked on 2026-12-08 against Buffer's own help centre ("Using YouTube Shorts with Buffer", "Sharing videos through Buffer"):
- Buffer supports YouTube Shorts only. The help article says it does not support long-form YouTube videos.
- Accepted shapes are square (1:1) and portrait (9:16), up to 3 minutes. L1 is 16:9 and 9:22.
- Custom thumbnails cannot be set through Buffer, and they are a core lever for long-form.
- The daily per-channel posting limit (2 posts on the Free plan) is already used by our two Shorts a day. Our Buffer
  plan tier itself is UNKNOWN.
- Buffer's GraphQL schema has a `type: regularVideo` value. It is undocumented in the help centre, so a 9-minute 16:9
  upload through it would be an unsupported path and could fail or be truncated without notice. We do not build on it.

**So Buffer stays Shorts-only, untouched.** A Buffer upgrade would not change this, because the limit is on support, not the plan.

## 2. Why not our own YouTube API project
YouTube's `videos.insert` documentation says uploads from unverified API projects are locked to private. Our project is
unaudited, and our tokens are deliberately read-only (`youtube.readonly`, `yt-analytics.readonly`).

## 3. Prepared route: R2 → audited uploader (Zapier "YouTube: Upload Video") → read-back
- **What the uploader supports:** title, description, video file URL, custom thumbnail, privacy (private, public or
  unlisted), `publish_at`, made-for-kids, category and subscriber notification (inspected 2026-12-08, read-only).
- **Zapier YouTube connections (read-only check, `channels?mine=true`, 2026-12-08):**
  - default "YouTube #2" → DAAS-Luxury (UC8ZLJvp…);
  - "YouTube #3" → DAAS-Finance (UCCb-9QM…);
  - "YouTube" → DAAS-Tech (UCUameOF…).

  There is **no connection for The Money Systems (L1) or DAAS-Business (L3)**. All three report `longUploadsStatus: eligible`.
- **Cost:** about one Zapier task per upload plus one for the thumbnail, so about 8 a month at one pilot a week. The
  Zapier plan and remaining tasks are UNKNOWN. If no tasks are available, the route stops; it does not buy anything.

### Flow (one video, one run)
1. **Pre-flight** (reads only; any failure = refused, no write):
   - owner route approval;
   - editorial APPROVE from both chatgpt and claude, bound to the media sha256;
   - the R2 bytes hash to that sha256;
   - the connection's own channel id equals the registry id;
   - content not already in the long-form ledger, and the media not used elsewhere;
   - the title is not already on the channel;
   - the slot is the channel's weekly long-form slot, at least 24 h ahead, and never a Shorts slot.
2. **Intent** is saved to `longform_publish_ledger.json` (never `publish_ledger.json`) before any call.
3. **Upload** as private with `publish_at` = the slot, so YouTube releases it at the slot whoever is online.
   - A timeout, error or missing id moves it to **QUARANTINED**, with no retry.
4. **Thumbnail:** a failure is retried alone. The video is never re-uploaded for it.
5. **Read-back:** channel id, private and publishAt = slot gives SCHEDULED. Anything else is QUARANTINED.
6. **After the slot:** a public read-back from the right channel gives PUBLISHED_VERIFIED.
7. **Reconcile quarantined items:** find the title on the channel.
   - Found: adopt its id and read it back.
   - Not found: stays quarantined for the owner, because an automatic re-upload could duplicate.

- **Executor once approved:** the existing operations-manager scheduled task (twice daily) runs steps 1 to 7 for any
  long-form item that has both approvals. It needs no new infrastructure and no manual upload. Because the video is
  uploaded as private with `publish_at`, release timing does not depend on when the task runs.

### Weekly long-form slots (America/Los_Angeles, DST-safe)
| Channel | Slot | Shorts slots it avoids |
|---|---|---|
| The Money Systems | Sat 08:00 | 00:00, 12:00 |
| DAAS-Finance | Sat 11:00 | 09:00, 21:00 |
| DAAS-Business | Sun 08:00 | 10:00, 22:00 |

### Isolation from Shorts
The two routes share nothing: separate ledger file, separate slots, separate transport (Buffer vs uploader), separate
workflow concurrency group and separate recovery. Each refuses the other's slots.

## 4. Five safe simulations (no network, fake YouTube), 2026-12-08: 5/5 PASS
Command: `python -m cimos_control.longform_publish simulate --shorts-ledger <live omega-ledger publish_ledger.json>`

| # | Scenario | Evidence |
|---|---|---|
| 1 | Happy path: thumbnail fails once and is recovered alone, then publish is verified after the slot | 1 upload; slot Sat 2026-12-12 08:00 PST; intent saved before the call; final PUBLISHED_VERIFIED |
| 2 | Duplicate prevention | Re-run refused `DUPLICATE_LEDGER`; fresh ledger refused `DUPLICATE_TITLE_ON_CHANNEL`; 1 upload total |
| 3 | Refused before any write | Wrong channel `CHANNEL_MISMATCH` (Finance connection for a Money Systems video); `EDITORIAL_APPROVALS_MISSING ['chatgpt']`; `OWNER_ROUTE_APPROVAL_MISSING`; `MEDIA_SHA256_MISMATCH`; 0 writes |
| 4 | Ambiguous upload (gateway timeout) | QUARANTINED, re-run refused, never retried; reconcile adopts the video if it landed (→ SCHEDULED), else it stays QUARANTINED for the owner; 1 upload each |
| 5 | Isolation from Shorts | Money Systems Sat 16:00Z and Finance Sat 19:00Z; neither is a Shorts slot; separate ledger file; live Shorts publish ledger byte-identical before and after (sha256 679e0deff4277580…) |

Unit tests also cover slots against Shorts slots across DST months, and that a request without approvals makes no call at all.

## 5. What production authorization needs (owner)
1. Approve the route: a YouTube write through Zapier's audited uploader, limited to the three pilot channels.
2. Connect The Money Systems (and, for L3, DAAS-Business) YouTube in Zapier. This is an OAuth sign-in only the owner can do.
3. Confirm the Zapier plan has tasks available (about 8 a month).

Until then the code is inert: no workflow calls it, and the `simulate` command is its only entry point.

## 6. Zapier verification (2026-12-08)
| Item | Finding | Status |
|---|---|---|
| Plan and remaining tasks | Not readable through the tools available here. Shown in the sidebar of the Zapier MCP dashboard (Plan Tasks / MCP Tasks) | **UNKNOWN**: owner to read it |
| Task cost of an upload | Zapier MCP tool calls are free during a promotion running 23 Nov 2026 to 5 Jan 2027. After that, Zapier's help centre says 1 task per successful call; older docs say 2. Failed calls cost 0 | ~2–4 tasks per video (upload + thumbnail, + reads); worst case ~16/month at 1 pilot/week |
| Free plan allowance | 100 tasks/month, shared with Zaps; no pay-per-task on Free, so usage pauses at the limit instead of billing | fits, if the plan is Free and not otherwise used up |
| File size / time | Zapier warns that files above ~100 MB may time out; YouTube upload must finish within Zapier's action window (community reports ~3 min) | L1 is 30.3 MB: inside the safe zone. Keep long-form under ~80 MB (crf 21 at 9 min gives ~30 MB) |
| Scheduling | The upload action has `publish_at`. Zapier's help text says it is partner-only, but YouTube's API only requires `privacyStatus: private` | Primary: private + `publish_at`. Fallback if rejected: upload private, then at the slot `videos.update` status→public via the Zapier YouTube API-request action, with read-back |
| Thumbnail | `thumbnail` field on upload, plus a separate "Update Video Thumbnail" action for an isolated retry | supported; requires a verified channel (all 3 connected channels report `longUploadsStatus: eligible`) |
| Permissions | The Zapier YouTube app requests youtube, youtube.upload, youtube.readonly, youtube.force-ssl, youtubepartner and yt-analytics(.readonly/monetary) | broader than our own read-only tokens; this is why the route needs owner approval |

## 7. Make as an alternative: not cost-neutral today
- **Size limit:** Make caps file size by plan: Free 5 MB, Core 100 MB, Pro 250 MB. L1 (30 MB) needs at least Core. The Make plan in use is **UNKNOWN** to me.
- **Protected scenario:** the only Make YouTube publisher is protected scenario 6980794, which is read-only and may not be reused. A new scenario plus a new YouTube connection would be required.
- **Claude can't run it:** Claude has no Make tools in this session, so every Make run would be another manual or ChatGPT step.
- **Verdict:** Zapier stays primary. Make becomes a fallback only if the owner confirms a Core-or-higher plan and approves a new scenario.

## 8. Minimum owner actions to connect The Money Systems and DAAS-Business
1. Open **https://mcp.zapier.com/api/v1/connect-auth/YouTubeV4CLIAPI?accountId=26072629**. This is the link Zapier returned for this account; signing in is the owner's alone.
2. Sign in with the Google account that manages **The Money Systems**. On Google's "Choose an account or brand account" screen, pick **The Money Systems** channel (UCy6ThXcWIpCXTcTlEuqKhbQ), then Allow.
3. Repeat steps 1–2 for **DAAS-Business** (UCRL1MlHlx1OfecFS914N7hQ).
4. Say "connected" in chat. Claude then lists the connections and checks each one's `channels?mine=true` id against the registry. A mismatch is reported, not used.

Nothing is uploaded by connecting. The route stays off until the owner approves it in writing.
