# CIMOS VNext Quality Recovery Design

## Objective
Protect DAAS-Facts and the wider CIMOS fleet from technically valid but commercially weak output. The system must fail closed when voice sounds robotic, when visuals are generic/repetitive, or when provider publication evidence is not reconciled.

## Production voice policy
Production-eligible voice must come from an approved neural/local TTS engine and carry explicit naturalness evidence. `espeak`, `espeak-ng`, and equivalent diagnostic/robotic engines are forbidden from satisfying production VOICE_QA. If neural TTS is unavailable or naturalness evidence is absent/failed, the job transitions to HOLD and remains recoverable; the renderer must not silently substitute robotic audio.

## Visual policy
Each short must contain scene-specific visual intent, non-trivial scene variation, a hook visual aligned to the opening claim, readable caption/safe-zone evidence, and sufficient motion/asset coverage to avoid generic slideshow output. Missing or repetitive visual evidence is a HOLD condition.

## Publish gate
The direct YouTube publisher receives only a package that passes the aggregate CIMOS VNext quality gate. A technically valid MP4 is insufficient. Mandatory evidence includes voice naturalness/engine approval, visual relevance/variety, required format gates, rights/policy/originality, and FINAL_AV_QA.

## Provider reconciliation
After YouTube readback, persist `content_id`, `video_id`, expected/actual channel ID, title, privacy status, upload/processing state, provider verification state, and observation timestamp into durable evidence. Replays for the same content ID must reconcile to the same provider identity and never duplicate-upload.

## Business acceptance
Quality outranks hourly volume. A held cycle is preferable to low-quality publication. The recovery is not complete until one fresh DAAS-Facts video passes the new gates, stages durably to R2, reaches the correct YouTube channel through the Make-independent path, returns provider evidence, and is reconciled durably. PUBLIC status must be reported separately from PROVIDER_VERIFIED.