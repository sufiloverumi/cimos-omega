# Review: AgriciDaniel/claude-youtube vs OMEGA ONE (2026-12-04)

Source: https://github.com/AgriciDaniel/claude-youtube, commit `84c3fa6` (2026-04-10), MIT licence. It was cloned into an
isolated folder and read only. None of its scripts were run, and nothing was installed. Branch
`staging/youtube-skill-techniques-20261204` is a draft PR and is **not merged**. No production authority, workflow, secret,
provider or spend changes.

## What the skill is

- A Claude Code plugin with 14 prompt sub-skills (audit, SEO, script, hook, thumbnail, Shorts, analytics, monetization,
  and others) and 9 reference guides of creator heuristics.
- 4 Python fetch scripts (Data API channel stats, transcripts via yt-dlp, Analytics API, competitor search) plus a
  local quota tracker.
- Optional DataForSEO integration (paid).
- It is written for one human creator working interactively. It has no pipeline, gates, ledger or experiment loop.
- Many of its statistics have no source. Examples: "AI narration = 70% lower retention", "13 s / 60 s bimodal peaks",
  "pattern interrupt = 23% higher retention".

## Comparison

| Area | claude-youtube | OMEGA ONE | Decision |
|---|---|---|---|
| Hook rules | 1-3 s hook, never "Hey guys / welcome back" | Fact, stake or number first, ≤20 words, generic-question block | **Adopted:** `HOOK_CHANNEL_GREETING` is now a blocking lint (greeting, "In this video", "Today we're going to…") |
| Shorts title | ~40 visible chars, keyword front-loaded | Title score with keyword in the first 6 words, ≤60 chars | **Adopted as advice:** keyword must sit in the first 40 characters (`KEYWORD_AFTER_FIRST_40_CHARS`), scored, not blocking |
| Description | First 125 chars carry the weight | Keyword in the first line | **Adopted as advice:** keyword within the first 125 characters |
| Loop ending | Last line calls back to the opening for replay | Not measured | **Adopted as measurement (E7):** `growth.features.ending` = loop / payoff / question (it reads past the required follow line). Today batches 24/30/31 are 59 payoff and 1 loop, so writers should include 1 loop ending per channel in batch 32 to give the arm data |
| Retention diagnosis | Cliff / mid-video valley / sawtooth / loop shapes | Drop-off numbers per curve | **Adopted:** heuristic shape label per curve in the dashboard (HOOK_CLIFF, MID_VALLEY, LOOPING, STEADY_DECLINE), marked uncalibrated |
| Viewed vs swiped (<60 % means test a new opening) | Studio metric | UNKNOWN (no API) | **Documented** for ChatGPT's Studio export; no code |
| Visual change every 2-3 s | Guide | 7 scenes (~8 s each) with continuous motion and diagram build-ups | **Not adopted now.** It is a renderer change, so it should be tested as a future experiment (E8), not imposed |
| Length 15-30 s / "avoid 30-45 s" | Unsourced study | E4 tests 30-45 s vs 50-60 s with a paired sign test | **Rejected as a rule.** E4 measures it on our channels |
| Freshness decay ~28-30 days | Guide | Milestones at 24 h / 72 h / 7 d | Consistent; nothing to change |
| Fetch scripts + quota tracker | Data API key, yt-dlp, local JSON quota file | Read-only OAuth collector with per-channel identity check, isolated failures, no secrets logged | **Not adopted.** Ours already does this; yt-dlp transcript scraping of competitors carries ToS risk |
| DataForSEO keyword volume | Paid API | none | **Rejected** ($10 ceiling, no new paid services) |
| Plugin installation | `install.sh` | none | **Rejected** (no wholesale install) |
| RPM / CPM tables | Unsourced ranges | Revenue UNKNOWN until real data | **Rejected** (no estimates presented as data) |

## Finding that affects E6 (verified on the official source)

The skill says that music in a Short cuts the creator's revenue (1 track = 50 %). YouTube's Shorts monetization policy
(support.google.com/youtube/answer/12504220, checked 2026-12-04) confirms this split, but only for music made available
by YouTube's music industry partners. A Short without such music sends all of its revenue to the Creator Pool. E6 beds
are synthesized in the repo and come from no partner catalogue, so they should not trigger this split. **Rule: E6 must
never switch to library or Creator Music tracks**, because each one would halve a monetized Short's pool allocation.
The same page says that from 2027-02-01, a share of the Creator Pool needs 10M qualified Shorts views in the last 90
days. This is now noted in `channel_dashboard`.

## Evidence

- New tests: `tests/test_youtube_skill_techniques.py` (5).
- Batches 30 and 31 still pass the tightened lint, with no greeting openers.
- Full suite result is in the PR.

## Merge conditions (owner, 2026-12-04 12:09 PT)

### 1. Monetization requirements, re-verified on official sources (2026-12-04)
- **YouTube Help 72851** (YPP overview): both thresholds need 1,000 subscribers, plus either 4,000 qualified long-form
  watch hours in 12 months or 10M qualified Shorts views in 90 days. Updated YPP terms start **2027-02-01**. A channel
  already in YPP must accept them in YouTube Studio by **2027-01-31** to keep full monetization. None of our six channels
  is in YPP, so nothing is due now. Recorded in `channel_dashboard`.
- **YouTube Help 13429240** (expanded YPP, checked earlier today): 500 subscribers, 3 valid public uploads in 90 days,
  and either 3,000 watch hours or 3M qualified Shorts views. Unchanged.
- **YouTube Help 12504220** (Shorts monetization):
  - Creators keep 45 % of their Creator Pool allocation.
  - Only music from YouTube's music-industry partners (or Dream Track) diverts revenue to licensing: 1 track sends half,
    2 tracks send two thirds.
  - Starting 2027-02-01, a Creator Pool share needs 10M qualified Shorts views in the last 90 days.
  
  E6's in-repo beds are neither partner music nor Dream Track. `music_policy.json` now states the source rule.

### 2. Genuine CTAs vs prohibited engagement bait
**YouTube Help 3399767** (fake engagement policy):
- Allowed: encouraging viewers to subscribe, hit the like button, share, or leave a comment.
- Prohibited: content that solely exists to incentivize engagement, sub4sub, and promoting metric-inflation services.

The first version of `packaging_score` (merged in #132) treated "like and subscribe" as blocking. That is stricter than
the policy, and it was wrong. `classify_cta` now uses three levels:

| Class | Examples | Effect |
|---|---|---|
| genuine | directive §5 lines ("Which one surprised you the most?", "If this helped, subscribe for more.", "Share this with someone who needs to know."), specific follow lines | none |
| generic (allowed) | "Like and subscribe!", "Smash that like button" | advice: make it specific to the video |
| prohibited | sub4sub, "comment to win", "first 50 commenters get…", giveaways, buying or getting free subscribers/views | **blocks the batch** |

Giveaways tied to engagement are an OMEGA rule (directive: no fake incentives). The YouTube page does not mention them.
Tests cover every example above. Batches 24, 30 and 31 contain no prohibited engagement.

### 3. Regression
The full local suite and an independent hosted run on the exact commit (`ci-verify.yml`, $0 on a public repository) are
recorded in PR #133 before merge.
