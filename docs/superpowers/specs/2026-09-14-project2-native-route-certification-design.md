# Project 2 Native Route Certification Design

## Goal

Prevent any Project 2 asset from publishing to an unverified or wrong account by introducing an explicit route manifest, fail-closed publish eligibility gate, native-first transport policy, and provider evidence ledger.

## Approved Architecture

Each content item must resolve through a route manifest before publish. A route defines the exact channel key, platform, provider account identity, content-fit requirement, primary transport, fallback transport, and required credential state.

Publishing is fail-closed. A job is eligible only when all of the following are true: `FINAL_AV_QA_PASS`, Typography V2 PASS, source/rights PASS, route fit PASS, exact provider identity verified, required native credentials authorized, and content ID present. No cross-post occurs by assumption.

Primary transports are native provider APIs: YouTube native, Meta native, and TikTok Content Posting API. Buffer is fallback-only when quota is healthy. Make is outside the critical path.

Every successful publish must persist provider evidence containing content ID, route ID, provider, exact account/channel identity, provider post/video ID, visibility/readback state, verification timestamp, and idempotency state.

## Project 2 Current State

`VN-004-AUTO` is VNext render-certified and R2 verified but remains publish-held with `PLATFORM_ROUTE_PROVIDER_NOT_VERIFIED`. Facebook Royal7 and TikTok millionluxury9 native transports are implemented but not authorized in GitHub Actions. YouTube DAAS-Facts native transport is provider-verified, but Project 2 content must not be routed there unless the manifest explicitly marks the content/channel fit as PASS.

## Route Manifest Contract

Manifest version: `1`.

Each route record must contain:
- `route_id`
- `channel_key`
- `platform`
- `expected_provider_identity`
- `content_domains`
- `primary_transport`
- `fallback_transport`
- `required_credentials`
- `provider_verified`
- `enabled`

Each content route decision must contain:
- `content_id`
- `route_id`
- `content_domain`
- `route_fit_status`

Allowed fit states are `PASS` and `HOLD`. Missing or unknown route data is a HOLD.

## Eligibility Gate

The gate returns `PUBLISH_ELIGIBLE` only when every required condition passes. Otherwise it returns `PUBLISH_HOLD` with explicit machine-readable reasons. It must never infer route fit, provider identity, credential authorization, or provider verification from platform availability alone.

## Provider Evidence Ledger

Evidence is immutable by content/route/provider post identity. A second write with the same content ID and route ID may only succeed when it points to the same provider post/video ID. A different provider post ID for the same content/route is an idempotency collision and must fail.

## Transport Policy

Native transport is mandatory where available and authorized. Buffer may be used only when its route is explicitly configured as fallback and quota health is confirmed. Make is not a production-critical dependency.

## Safety / Policy Constraints

- No publish without exact-account identity verification.
- No publish without final measured A/V QA evidence.
- No publish without source/rights evidence.
- No publish to a channel solely because credentials exist.
- No automatic expansion to the remaining 12 channels from this work.
- Existing DAAS-Facts provider certification must not be weakened.

## Completion Criteria

This architecture is implemented when route parsing, fail-closed eligibility, evidence-ledger idempotency, and workflow-level route checks all pass CI. Wave 1 remains incomplete until Royal7 and millionluxury9 receive valid native credentials and fresh provider-verified posts.