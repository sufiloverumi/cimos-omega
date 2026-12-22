# Community post automation: blocker investigation (2026-12-07)

Owner directive "Community Automation Blocker Elimination". The target is 100 % autonomous Community publishing with
zero recurring owner involvement, at ≤ $10/month, without private APIs, credential sharing or platform-rule bypass.

## Test evidence (this session)
| Test | Result |
|---|---|
| Our Google Cloud project: `GET /youtube/v3/posts` (read-only token) | 6 channels × 2 documented hosts = **12/12 HTTP 404**, analytics run 47930995523 (`community_api: NOT_AVAILABLE` in `omega-ledger/youtube_analytics.json`) |
| Zapier's Google Cloud project (our connected YouTube account), same call | **HTTP 404 "Method not found"**. The second host is not allowed by Zapier |
| Official reference (posts.insert, posts, revision history 2026-11-16) | Pilot for "select launch partners (approved Google Cloud projects)"; GA planned 2027. Text and image only, immediate publish, no scheduling. Needs a write scope (`youtube.force-ssl`, `youtube` or `youtubepartner`). No application form or link |
| YouTube Help 7124474 | Posts can be published via Canva, Hootsuite, Sprinklr and Sprout Social. Studio schedules every post type natively |
| Buffer help | YouTube Community posting not available |
| Canva | Scheduling needs Canva Pro or Teams (Pro is about $120/year) |

## Alternatives

| # | Route | Feasible | Compliant | Automation of publishing | Extra cost | Security | 6 channels | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | YouTube posts API (own project) | **No, today** (pilot-gated) | Yes | 100 % when open (text and image; no polls or quizzes) | $0 | Needs a write-scope token per channel (owner decision) | Yes | 12/12 × 404 |
| 2 | Request pilot access | Unlikely (launch partners only, no public form) | Yes | 100 % if granted | $0 | Same as 1 | Yes | Docs: no form or link |
| 3 | Zapier / Make YouTube API calls | No (same pilot gate, Zapier's project gets 404) | Yes | 0 % | $0 | n/a | n/a | Zapier 404 |
| 4 | Buffer, Metricool, Publer, other free schedulers | No Community posting | Yes | 0 % | $0 | n/a | n/a | Buffer help |
| 5 | Hootsuite / Sprout Social / Sprinklr (named partners) | Likely (their API scheduling of YouTube posts not verified) | Yes | Up to ~100 % | **$79-$249+/month** | Third-party access to all channels | Yes | Pricing; YouTube Help 7124474 |
| 6 | Canva Pro Content Planner (named partner) | Yes, manually | Yes | Partial: drag-and-schedule in Canva, no verified API for the planner | about $10/month (= whole budget) | Canva gets channel access | Yes | Canva pricing/help |
| 7 | Studio native scheduling (current) | Yes | Yes | ~95 % of the work automated; the scheduling click is manual | $0 | No new access | Yes | YouTube Help 7124474 |
| 8 | Browser automation of Studio / private InnerTube endpoints / cookie reuse | Technically yes | **No** (YouTube terms; private API; channel-security risk) | n/a | n/a | High | n/a | Rejected |

**Conclusion:** no compliant route gives 100 % autonomous Community publishing within $10/month today.
- The only fully automatic compliant routes are the posts API (closed to us, evidenced) and the paid named partners (over budget).

## Closest achievable automation (implemented)
- **Automatic (PR #146):** plan, research, writing, gates, graphics, promo selection, timing, weekly frequency control, and measurement (including the daily series in PR #146/#147).
- **Owner step:** one Studio scheduling session per week (~1-1.5 h at 2/day across 6 channels; ~45 min at 1/day).
- **Reduce the session:**
  - lower the frequency in `omega-one/policy/community_policy.json`;
  - weight the mix toward image posts (the only type that can also reach the Shorts feed);
  - schedule two weeks at once if Studio's scheduling horizon allows it.

## Automatic detection of supported access (implemented, PR #147)
- **Daily probe:** every analytics run checks the posts API for every channel on both hosts (read-only, no new scope or cost) and writes `community_api` (AVAILABLE / NOT_AVAILABLE / UNKNOWN).
- **Weekly check:** the operations manager re-reads the posts.insert reference weekly and checks the daily `community_api` value. On AVAILABLE, or a reference change that opens access, it notifies the owner with one decision:
  - approve a separate write-scope token per channel for Community publishing;
  - Claude then builds the publisher (text and image posts, published on schedule by the existing heartbeat) behind the same gates;
  - polls and quizzes stay in Studio until the API supports them.

## Owner decisions available now
1. Keep the weekly Studio session (current, $0).
2. Lower the frequency to cut the session time.
3. Approve a paid named partner (Hootsuite / Sprout / Sprinklr): this exceeds the $10 ceiling and needs a budget change.
4. Optional, $0: ask YouTube about posts-API pilot access through YouTube API Services support. Low probability; no public form exists.

## Weekly re-check 2026-12-15
- posts reference (page updated 2026-12-11): still "in a pilot phase with access limited to select launch partners (approved Google
  Cloud projects)"; general availability planned for 2027; no application route stated; text and image only; inserts publish at once.
- Help 7124474: the same four platforms (Canva, Hootsuite, Sprinklr, Sprout Social); the page does not say any is free.
- Daily probe: `community_api` NOT_AVAILABLE; `api_docs.alert` false. No compliant zero-cost automatic route. Studio stays the fallback.

## Weekly re-check 2026-12-22
- posts and posts.insert reference (pages updated 2026-12-11): unchanged; pilot for approved Google Cloud projects, GA planned 2027,
  no application route, text and image only, immediate publish (no scheduling).
- Help 7124474 not re-read this week (2026-12-15 reading stands). Daily probe: `community_api` NOT_AVAILABLE; `api_docs.alert`
  false (2026-12-21 22:16Z). No compliant zero-cost automatic route. Studio stays the fallback.
