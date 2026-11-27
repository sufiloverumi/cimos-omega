# Live Buffer reconciliation, 2026-11-27 ~14:49 PT

**Source: reported by ChatGPT.** Claude has no Buffer credentials and did not re-read the posts. Nothing below was modified in Buffer.

| Fact | Value |
|---|---|
| Posts read individually | 8 of 8 (7 unique assets + 1 held LLC duplicate) |
| State of all 8 | `draft`; dueAt, sentAt, externalLink, error all null |
| Published / scheduled | 0 / 0 |
| Held duplicate (Money Systems `001_llc_vs_s_corp.mp4`, `6af52c7dcb4c7286fd0d715f`) | stays HOLD; never published, never redirected |
| Buffer channels | all six connected and unlocked |
| Luxury | YouTube `UC8ZLJvp0IZEqDSXn4HSnd9A`, Buffer `6af24d0962b70b94b0d7a8aa` |
| Tech | YouTube `UCUameOFTqAg_kS7bfxrRvVg`, Buffer `6af24d2e62b70b94b0d7a9b4` |

Not reported (so not checked): each post's `channelId`, and whether the draft still holds its video asset.

## What changed in the repo from this evidence
* `channels/six_channel_registry.json`: Luxury/Tech IDs recorded, all six `publish_ready`; slots set to your Pacific proposal (Luxury 03/15, Tech 06/18, Finance 09/21, Business 10/22, Money 00/12, Facts 01/13). Slots remain "proposed, awaiting owner confirmation".
* `buffer_reconcile_report_live_2026-11-27.json`: 8 x DRAFT; 7 x KEEP_DRAFT_UNPUBLISHED, 1 x HOLD_DUPLICATE_HUMAN_DECIDES.
* `publish_ledger_seed.json`: 7 drafts seeded as SUBMITTED (name-based media identity); duplicate refused by the ledger (`MEDIA_ALREADY_USED`). This is what stops the 7 filenames from ever being resubmitted as new posts.
* `seven_assets_recovery_manifest.json`: `buffer_state` = DRAFT for all 8.
* Defect fixed: `buffer_reconcile` raised a false "two channels share one Buffer channel" whenever `channelId` was absent. Absent now means "not checked". Regression test added.

## Consequence for recovery
Regeneration plan with this report: 7 x `HOLD_BUFFER_STILL_HOLDS_MEDIA`, 1 x never. Because the drafts exist, the first recovery route is the video attached to each Buffer draft (open the draft and download), not regeneration. Regenerate only if a draft has no usable video, and only after you cancel/replace that draft yourself.

## Slot caveat
Business 10:00/22:00 differs from the legacy 09:15/21:00 configs, and Make's independent monitor spec only covers Luxury/Tech/Finance. Confirm before the first scheduled post.
