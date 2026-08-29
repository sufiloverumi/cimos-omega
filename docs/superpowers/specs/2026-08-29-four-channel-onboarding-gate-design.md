# CIMOS Four-Channel Onboarding Gate Design

**Date:** 2026-08-29
**Status:** Approved

## Goal

Make CIMOS onboarding a mandatory admission gate for every production channel. A channel may enter production, render, queue, or publish only after the canonical onboarding preflight records it as `ONBOARDED`.

## Pilot Registry

| channel_key | Make YouTube connection | Expected YouTube channel ID | Expected identity |
|---|---:|---|---|
| DAAS-BUSINESS | 10596993 | UCRL1MlHlx1OfecFS914N7hQ | DAAS-Business / @daas-business |
| DAAS-LIVE-MEDIA-GROUP | 10664338 | UCeGXroNr7OPtCgjrFjIq7wg | DAAS LIVE Media Group LLC / @daaslivemediagroupllc |
| DAAS-ANIMATIONS | 10745496 | UCoHBF3xu0GISVzAd-iF5cuw | DAAS-Animations / @daas-animations |
| DAAS-LUXURY | 10745509 | UC8ZLJvp0IZEqDSXn4HSnd9A | DAAS-Luxury / @daas-luxury |

## Mandatory Checks

For each channel the onboarding preflight must establish all of the following from evidence rather than assumption:

1. YouTube credential/connection is authorized and usable.
2. Live YouTube identity matches the expected channel ID.
3. Channel key is present in the approved pilot registry.
4. Metadata/branding profile exists for the channel and is not a cosmetic clone of another pilot profile.
5. Required policy declarations are explicit for the content lane; unknown values cannot silently default into approval.
6. A publish adapter exists for the exact verified connection.
7. The channel can be routed independently so failure of one channel does not block already-onboarded peers.

## States

- `ONBOARDING_PENDING` — registered but not evaluated.
- `ONBOARDING_VERIFYING` — preflight in progress.
- `ONBOARDED` — every mandatory check passed.
- `HOLD` — recoverable missing dependency; production/publish prohibited.
- `BLOCKED` — identity mismatch, unauthorized connection, policy failure, or other critical defect; production/publish prohibited.

No channel is treated as onboarded merely because its OAuth connection exists.

## Enforcement

The production/render/publish control paths must use the approved channel registry and require `ONBOARDED` before admitting work. Existing public publishing schedules are not triggered by onboarding itself. The first four-channel onboarding run is evidence-only: it may read identities and write onboarding state, but it must not upload or publish media.

## Failure Isolation

Each channel is evaluated independently. A HOLD/BLOCKED result for one channel cannot downgrade an already-proven peer. Identity mismatch is fail-closed.

## Evidence

Each onboarding result records channel key, expected channel ID, observed channel ID, connection ID, individual gate outcomes, final state, timestamp, and reason when not onboarded. Results are suitable for later audit/reconciliation.

## Initial Migration

The legacy Make scenario `CIMOS CORE — Content Execution Engine — CHANNEL ONBOARDING PREFLIGHT v0.13.1` (5955487) currently contains a CH-002-only identity path. Migration replaces that single-channel assumption with the four-channel registry above and preserves the existing normal content-engine route. The scenario remains non-publishing during preflight.

## Success Criteria

The migration is complete when all four pilot channels have been evaluated by the formal gate, every observed identity matches the expected ID, each result has an explicit final onboarding state, no onboarding execution publishes media, and downstream production/publish admission can consume the onboarding state.