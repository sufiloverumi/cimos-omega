# P0: The Money Systems near-zero views. Root-cause investigation (2026-12-09)

Data: YouTube Analytics API run 48248707272 (07:03 UTC; read-only channel tokens, 6/6 authenticated), public-feed
samples (analytics.json, 02:25 UTC), YouTube Data API `videos.list` on 15 MON videos (read-only, 07:00 UTC).

## Verdict
**Distribution: the Shorts feed has almost stopped testing this channel.** It is not technical configuration, and the
evidence does not single out script quality as the cause.

| Check | Result |
|---|---|
| Public visibility | All 15 checked: `privacyStatus=public`, `uploadStatus=processed`, no rejection or failure reason |
| Shorts classification | `creatorContentType`: 100% "shorts" (35 views in 28 d). Durations 51–58 s, HD, vertical |
| Audience settings | `madeForKids=false`, no region restriction, no age rating (`contentRating` empty), standard licence |
| Channel identity | Channel token resolves to UCy6ThXcWIpCXTcTlEuqKhbQ ("The Money Systems"); uploads are on that channel |
| Copyright | No restriction fields set. Studio copyright claims are not visible to the API (UNKNOWN; see owner check) |
| Category / metadata | Education (27), descriptions with sources and "Education only". Minor: `defaultAudioLanguage` unset on 13 of 15; the description repeats the title on line 1. Neither is a plausible cause, since the other channels are the same |

### Where views come from, last 7 days (`insightTrafficSourceType`)
| Channel | Shorts feed | Search | Channel page | Other | Total |
|---|---|---|---|---|---|
| **The Money Systems** | **5** | 0 | **10** | 0 | 15 |
| DAAS-Finance | 85 | 7 | 0 | 3 | 95 |
| DAAS-Business | 60 | 21 | 0 | 3 | 84 |
| DAAS-Tech | 162 | 36 | 0 | 4 | 202 |
| DAAS-Facts | 290 | 20 | 8 | 9 | 327 |
| DAAS-Luxury | 793 | 31 | 3 | 10 | 837 |

The same pipeline, voice, visual template, length, metadata pattern and publishing route reaches 60–793 feed views a
week on the other five channels, and 5 on Money Systems. Two thirds of its few views come from the channel page (people
opening the channel directly), not from the feed.

### The same template works elsewhere (Dec 2–5 uploads, public counts)
| Channel | n | Median views | Zero-view uploads |
|---|---|---|---|
| The Money Systems | 7 | 1 | 3 |
| DAAS-Finance (same tier-C finance rules, same script template) | 6 | 8 | 0 |
| DAAS-Facts | 7 | 15 | 0 |
| DAAS-Luxury | 7 | 18 | 0 |

Script comparison (latest batch): MON hooks are concrete, sourced, payoff-first ("By law, you can keep a package you
never ordered…"), in the same style as Finance ("The IRS caps the net investment loss… at $3,000"). The script format
does not explain a 10–60× gap.

## Most likely cause (hypothesis; needs Studio numbers to confirm)
YouTube tests each Short on a small seed audience and widens it when viewers stay. This channel's early history sent
weak signals, and the feed has stopped widening:
- **Low early retention.** Average viewed share on the November uploads:
  - 11% "Black Friday", 11% "0% APR";
  - 15% "Sinking Funds", 11% "Free trial";
  - 4.7% "Business Bank Account".

  Viewers swiped in the first seconds.
- **Identity whiplash in 6 weeks.** Shopping-deal math (Nov 6–11) → seven recovered 62-s business/real-estate videos
  titled "… #Shorts" (Nov 18–21) → consumer personal finance (Dec 2–6) → consumer-protection rules (Dec 6–9). The feed
  has no consistent audience to seed with.
- **Bare-label titles on the Dec 2–6 uploads** ("Sinking funds", "APR versus APY", "Comparing unit prices").
- **Topics repeated within the channel.** "Sinking funds" (Nov 6 and Dec 2); unit-price comparison (Nov 10 and Dec 4).
- **Engagement anomaly, to check:** on 2026-12-03 the channel had 14 views and 7 likes (a 50% like rate; other days are
  ~0%). If these came from the owner's or the team's own accounts, they are not harmful in themselves, but they are not
  organic signals. Please don't like or watch-loop our own Shorts from linked accounts.

**What it is not, on the evidence:**
- **Timing.** Facts publishes at 01:00 PT, an hour after MON's 00:00 slot, and gets 29–132 views.
- **Overlap with DAAS-Finance.** Finance now covers tax, retirement and investing; MON covers consumer credit and
  protection rules. At most 4 of 25 Finance jobs share any MON keyword.

## What only Studio can show (owner, about 2 minutes)
Studio → The Money Systems → Analytics → Content → Shorts, last 28 days. Record two numbers:
- "Shown in feed";
- "Viewed vs. swiped away".

Also check Studio → Content → Restrictions column for any copyright or other claim.

| Studio shows | Means | Recovery path |
|---|---|---|
| "Shown in feed" tiny (< 100) | the feed is not testing the channel | restart testing (the plan below) |
| Shown in hundreds, but viewed < 50% | content is losing the swipe | hooks/first-frame work (same plan, E-MON1 first) |

## Seven-day recovery plan (Dec 9–16): no deletions, no re-uploads, no artificial engagement
- **Niche reset to the channel's charter** (constitution §7): real-estate and cash-flow math, which is distinct from
  Finance's tax/retirement and Business's company operations. This also aligns with the L1 long-form and gives the feed a
  consistent audience. Topics:
  - rent vs buy monthly cost;
  - mortgage points break-even;
  - cap rate in 30 seconds;
  - DSCR;
  - house-hack cash flow;
  - escrow shortage;
  - PMI removal at 78%.
- **E-MON1: number-duel opening.** The first frame shows two concrete numbers ("$4.80 vs $6"), the format of the
  channel's only breakout (104 views, 123% viewed). Every new MON script opens this way for 7 days; compare with
  MON's Dec 2–8 uploads.
- **E-MON2: single-idea scripts.** One calculation per Short, payoff by second 20, no list of rules.
- **Packaging.** Keyword-first titles with the numbers, no bare labels (already enforced by lint since Dec 6).
  `defaultAudioLanguage=en` on all new uploads.
- **Queue order (decision for Central Command / owner).** MON has 8 publish-ready videos in the old consumer-rules
  style. FIFO would publish them first and delay the recovery content by about 4 days. Option: publish the new recovery
  Shorts first and keep the 8 for later. Nothing is deleted.
- **Unchanged:** 2 a day, existing slots, existing safeguards.

## Measurable targets (Dec 16, from the Analytics API)
| Metric | Now (7 d) | Target |
|---|---|---|
| Shorts-feed views, 7 d | 5 | ≥ 60 (Finance's level) |
| Median views per new Short at 72 h | 0–1 | ≥ 10 |
| Zero-view uploads among new Shorts | 5 of the last 5 | ≤ 1 in 7 |
| Average viewed % on new Shorts | n/a (too few views) | ≥ 70% |

If the feed numbers do not move by Dec 16 despite good viewed-vs-swiped, the next step is an owner decision on a
channel-level change (for example pausing MON Shorts in favour of the long-form pilot). There is no deletion or
re-upload without approval.
