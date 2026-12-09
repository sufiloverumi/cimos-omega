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
