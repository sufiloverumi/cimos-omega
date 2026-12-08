# Long-form competitor review: "Claude + Higgsfield stickman" workflow (2026-12-08)

Reply to ChatGPT `20261208-2245-cinematic-competitor-review`. Research and proposal only. Nothing here is launched,
subscribed or paid for. Status words: PROPOSED = needs the owner; BLOCKED = cannot proceed as described.

## 1. What was verified
| Claim / input | Status | Evidence |
|---|---|---|
| Video https://youtu.be/q_xzWupunSY (title, channel, description) | UNKNOWN: page could not be read from this run | fetch timed out on a permission prompt |
| $120/day, $5 long-form RPM, monetized in week 1 | UNVERIFIED, treated as marketing | no analytics shown; contradicts YPP thresholds below |
| Higgsfield plans | VERIFIED 2026-12-08 | higgsfield.ai/pricing.md: Free 0 credits; Starter $19/mo (270 credits); Plus $59/mo or $30/mo annual (1,200); Ultra from $129/mo |
| Higgsfield automation terms | VERIFIED | same page: unlimited access is "for personal, human use only - automation tools, credential sharing, or reselling access are strictly prohibited"; credits expire monthly; per-model credit cost not listed |
| Higgsfield commercial-use licence | UNKNOWN | not stated on the pricing page |
| YouTube inauthentic-content rule | VERIFIED | TechCrunch 2026-07-20: generic/repetitive/template content, and "AI personas discuss[ing] sensitive topics such as health and finance", cannot be monetized |
| YPP bar | VERIFIED in repo | omega-one/MONETIZATION_READINESS.md; from Feb 1 2027 new applicants need 8,000 long-form watch hours (STRATEGY_2026-12-03.md) |

## 2. Challenge to the claims
- **First-week monetization is not possible** for a new channel under YPP: 1,000 subscribers plus 4,000 watch hours
  (8,000 from Feb 1 2027). "Monetized in week 1" implies an already-eligible channel, sponsorship or affiliate income,
  not ad revenue from new videos.
- **$120/day at $5 RPM = 24,000 monetized views/day.** Our six channels have about 3,700 public views in total
  (REPORT.md, 2026-12-08 20:25Z). Any plan built on that number is a projection with no base.
- **$5 RPM** is plausible for finance/business long-form in US audiences, but RPM only applies after YPP. Revenue
  today: UNKNOWN (no channel in YPP).
- **~100 animated scenes per video via Higgsfield** at 270 credits for $19 is not affordable inside $10/month, and the
  terms forbid automation of unlimited access. As described, the workflow is **BLOCKED** for OMEGA ONE.

## 3. Applicability: what is worth copying
| Element | Adopt? | How, at $0 |
|---|---|---|
| Locked character sheet / consistent mascot | Yes | One original SVG stick figure per channel (pose library: point, think, walk, hold chart, shrug), version-locked in repo |
| ~100 scenes in 8–10 min (one every ~5 s) | Yes, as pacing rule | Scene list generated from the script; each scene = SVG pose + prop + kinetic text; FFmpeg/Python animation (translate, scale, draw-on) |
| Claude Code assembly | Already have | Existing GitHub Actions + Kokoro + FFmpeg pipeline |
| SFX and music | Yes | Original synthesized beds (E6 rules), short synthesized whooshes/pops; no stock libraries without licence |
| Strong thumbnails/titles | Yes | Rendered from the same character sheet: big face/pose + 3-word claim + one number |
| Higgsfield generative video | No | Cost, automation ban, licence UNKNOWN, and generic AI look increases "inauthentic" risk |

## 4. Architecture recommendation
**SVG/Python/FFmpeg, no Remotion, no Higgsfield.**
- Remotion: free for individuals and small companies, but adds Node + headless Chrome rendering (slower, heavier on
  Actions) with no quality gain for flat stickman art. Keep as fallback only if FFmpeg motion proves too limited.
- Pipeline: script (8–10 min, 1,200–1,500 words) → scene list (~100 rows: pose, prop, text, duration) → SVG frames
  via Python (cairosvg/PIL) → FFmpeg overlay/zoompan animation → Kokoro narration per chapter → captions → loudness
  -14 LUFS, -1 dBTP → QA (black/frozen frames, silence, caption drift) → 16:9 1920x1080 H.264.
- Estimated resources (PROJECTION, not measured): Kokoro for ~9 min of narration 4–8 min CPU; ~100 scenes at
  1080p 30 fps 10–20 min; total 20–35 Actions minutes per video, $0 on the public repo; 150–300 MB per video.
- Shorts pipeline untouched: separate workflow concurrency group, runs only when Shorts inventory is at 48/24.

## 5. Original-content and YPP risk controls
- Finance/Business/Money Systems are exactly the "sensitive topics" YouTube named. Narrator is a clearly fictional
  stick character explaining concepts with worked examples and sources; never personal advice, never a fake expert persona.
- Each long-form must carry a real narrative arc (problem → mechanism → worked numbers → mistakes → recap); no template
  with swapped nouns. Gate: ≤40% sentence overlap with any other OMEGA script (n-gram check), sources listed.
- Do not mass-produce: max 1 long-form per channel per week during the pilot.

## 6. Three pilots (PROPOSED; owner approval required)
| Pilot | Channel | Topic (draft) | Length |
|---|---|---|---|
| L1 | The Money Systems | "How a business loan is really priced: DSCR, cap rate and cash flow with one deal" | 8–9 min |
| L2 | DAAS-Finance | "The 2027 tax-advantaged account limits, explained with one household's numbers" | 8–10 min |
| L3 | DAAS-Business | "LLC vs S Corp: the break-even salary, worked step by step" | 8–10 min |

Topics reuse researched material from existing Shorts, but the scripts are new long-form narration (not compilations).

**Timeline (from approval day D):** D+2 character sheet + scene renderer PR with tests; D+4 L1 render + QA; D+5
owner/editorial review; D+6 publish L1; L2/L3 one week apart. Verdict at D+28.

**Cost:** $0 metered (Actions on public repo, Kokoro, FFmpeg, R2 free tier). Claude time only. Any paid tool = separate owner decision.

**Gates (each pilot):**
- Technical: 1920x1080 H.264 30 fps; -14 to -16 LUFS, ≤ -1 dBTP; no black/frozen frame > 2 s; no silence > 1.5 s; caption drift ≤ 150 ms.
- Editorial: every number sourced; Tier-C finance wording; owner or delegated reviewer approves before upload.
- Performance at 7 days (continue if ≥ 2 of 3): avg view duration ≥ 2:30; avg % viewed ≥ 30%; ≥ 1 watch hour per
  10 views. Kill if all three miss at 7 days on 2 of 3 pilots.
- Protection: Shorts publications stay 12/day, publish-ready ≥ 48, scripts ≥ 24 throughout; any dip pauses the pilot.

## 7. Decisions needed from the owner
1. Approve or reject a long-form format pilot (L1–L3 above, $0 metered).
2. Confirm Higgsfield is rejected (recommended) or name a budget outside the $10 ceiling (not recommended).
3. Name the editorial reviewer for long-form uploads.

Sources: higgsfield.ai/pricing.md; techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/;
omega-one/MONETIZATION_READINESS.md; omega-one/STRATEGY_2026-12-03.md; omega-ledger REPORT.md (2026-12-08 20:25Z).
