# CIMOS Generator Router Fallback Design

## Goal
Remove Gemini as a mandatory production dependency while preserving CIMOS QUALITY VNext v1.0, channel isolation, zero-cost continuity, and provider-backed verification.

## Approved flow
Demand -> Gemini primary -> OpenAI/ChatGPT fallback -> deterministic CIMOS fallback -> existing VNext validation -> render.

## Rules
- Gemini/OpenAI provider errors never consume a channel/content attempt.
- Provider health is separate from channel/content health.
- 429/auth/outage/timeout are provider failures and cause failover.
- A deterministic zero-cost fallback must remain available when both providers fail.
- Fallback output must preserve the existing creative seed contract: demand_id, channel_key, topic, editorial_angle, hook, script, title, description, seo_primary_query, thumbnail_promise, opening_visual_pattern, opening_audio_pattern, scene_prompts, source_evidence_count.
- Scripts remain 130-150 words; scenes remain exactly 7; no QA/policy bypass.
- Existing READY/provider IDs/inventory are untouched.
- Failover is automatic; no manual channel quarantine solely because one provider is unavailable.

## Acceptance
1. Gemini failure returns a valid OpenAI result without changing the channel attempt.
2. Gemini + OpenAI failure returns a valid deterministic CIMOS seed.
3. Deterministic seed has exactly 7 scenes and a 130-150 word script.
4. Unknown channel fails closed.
5. Existing producer/VNext tests remain green.
6. Make scenario uses existing OpenAI connection when Gemini fails.
7. Live Make proof is required before incident #32 can close.