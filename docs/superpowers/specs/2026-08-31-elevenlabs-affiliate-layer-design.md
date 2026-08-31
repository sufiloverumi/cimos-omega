# CIMOS ElevenLabs Affiliate Layer — Design

**Approved:** 2026-08-31

## Goal
Add a policy-safe, measurable ElevenLabs affiliate monetization layer to CIMOS QUALITY VNext v1.0 and Project 2 without making ElevenLabs a required production dependency or authorizing paid-credit consumption.

## Canonical affiliate destination
`https://try.elevenlabs.io/3ma4dc5po9aq`

This exact URL is immutable for the ElevenLabs affiliate layer unless the user explicitly replaces it. No shortening, substitution, or alternate destination is allowed.

## Content policy
Affiliate-oriented content must remain useful editorial content first. It may discuss natural AI narration, voice QA, faceless-channel production, and production economics, but must not make unsupported claims about YouTube algorithms, quality-filter bypasses, network performance data, or provider usage.

The first experiment uses the faceless-channel / Voice QA angle, rewritten to avoid unsupported algorithm claims.

## Disclosure
Every affiliate-oriented publish package must clearly disclose the relationship near the affiliate destination:

`Affiliate disclosure: I may earn a commission if you sign up through this link, at no extra cost to you.`

Disclosure must not be hidden behind ambiguous wording.

## Metadata contract
Eligible affiliate identities carry:
- `monetization_type=AFFILIATE`
- `affiliate_provider=ELEVENLABS`
- `affiliate_url=https://try.elevenlabs.io/3ma4dc5po9aq`
- `cta_variant=<experiment variant>`
- `affiliate_disclosure=PASS`

## VNext integration
Affiliate content does not bypass any CIMOS QUALITY VNext v1.0 gate. New affiliate content requires the normal VNext certification before READY/publish. Missing disclosure or destination mismatch is fail-closed as `HOLD_MONETIZATION` or `HOLD_QUALITY`.

ElevenLabs is an optional monetization/premium voice route, not a mandatory TTS dependency. Existing Gemini quota circuit-breaker behavior remains intact. No ElevenLabs paid-credit use is authorized by this design.

## First experiment
Use the safer Variant 1 concept:

Hook: `Your faceless channel can have great visuals and still lose viewers if the narration sounds obviously synthetic.`

The script should explain why natural pacing, pronunciation, emphasis, pauses, and Voice QA improve viewer experience without asserting that YouTube directly penalizes synthetic narration.

CTA: `If you want to test a more natural AI voice for your own workflow, I’ve linked ElevenLabs in the description. It’s an affiliate link, so I may earn a commission at no extra cost to you.`

## Measurement
Where signals are available, associate affiliate content with views, link clicks, registrations/conversions, and commission. Compare CTA variants without allowing affiliate performance to override general editorial/quality policy.

## Safety invariants
- Never publish an affiliate identity without VNext certification.
- Never publish an ElevenLabs affiliate identity with a destination other than the canonical URL unless explicitly reauthorized.
- Never claim CIMOS uses ElevenLabs unless that is true for the specific published asset.
- Never imply guaranteed views, algorithm bypass, revenue, or conversion.
- Never spend ElevenLabs credits solely because the affiliate layer exists; paid usage requires separate authorization.
