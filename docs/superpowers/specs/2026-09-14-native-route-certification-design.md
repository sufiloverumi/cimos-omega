# Native Route Certification Design

## Purpose
Create a permanent, fail-closed routing control layer between certified media and platform publishing so CIMOS can never publish content merely because a transport is available.

## Approved architecture
1. Every publishable asset must have an explicit route manifest entry naming the content ID, intended channel key, provider, expected provider account/channel identity, niche fit, transport, and required quality/evidence gates.
2. Publishing is denied unless route fit is PASS, FINAL_AV_QA_PASS is present, typography/source/rights gates are PASS, the route is enabled, and the provider identity is proven against the manifest.
3. Native transports are primary: YouTube native, Meta native, TikTok Content Posting API. Buffer is fallback only when its quota is healthy; Make is not part of the critical publishing path.
4. Provider evidence is durable and idempotent. A successful publish records content ID, channel key, provider post/video ID, expected and actual provider identity, visibility/state, readback evidence, and verification timestamp.
5. Route certification is per channel. Wave 1 is not complete until DAAS-Facts, Royal7, and millionluxury9 each have a fresh provider-verified publish under this gate.
6. VN-004-AUTO remains held until its manifest explicitly authorizes a destination; render certification alone is insufficient.

## Data contract
`ops/routes/publish_routes.json` is the authoritative manifest. Each route contains:
- `content_id`
- `channel_key`
- `provider`
- `transport`
- `expected_provider_id`
- `expected_provider_name` when stable/available
- `route_fit` (`PASS` required)
- `enabled`
- `required_gates`

The initial manifest contains known Wave-1 channel identities but does not authorize VN-004 to an unproven destination.

## Runtime behavior
`cimos_control.route_certification` loads and validates manifest entries and evaluates publish eligibility. Missing entries, duplicate content routes, disabled routes, unknown providers/transports, missing provider identity, or any failed/missing evidence gate return HOLD; none are silently bypassed.

Provider identity verification is provider-neutral at the routing layer. Transport workflows supply observed provider identity/readback and must match `expected_provider_id` before publishing or certifying.

## Evidence model
A route certification record is written only after provider readback succeeds. Records live under `ops/provider_ledger/<CHANNEL_KEY>/<CONTENT_ID>.json` and retain provider-specific IDs plus exact expected/actual identity. Existing YouTube provider-ledger behavior remains compatible.

## Safety and rollout
- No automatic public publish is introduced by this change.
- Existing certified DAAS-Facts publishing remains untouched.
- Royal7 and millionluxury9 stay blocked until native credentials are present and identity probes pass.
- VN-004 stays `PLATFORM_ROUTE_PROVIDER_NOT_VERIFIED` until an explicit, niche-correct manifest route is approved by evidence.
- Buffer primary remains disabled during its exhausted rolling quota.

## Verification
TDD must prove: explicit valid route passes; missing/duplicate/disabled/wrong-fit routes fail; quality/source/rights/typography failures fail; provider identity mismatch fails; VN-004 has no authorized route by default; and provider evidence cannot be recorded against a mismatched route.
