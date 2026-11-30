# FAC-20261128-001 "Why honey almost never spoils": acceptance criteria

Two separate gates. **Gate T (technical)** decides whether the *pipeline* worked. **Gate E (editorial)** decides whether the *video* may be
public. A video can pass T and fail E. That outcome is a successful pipeline test, not a publication.

| Outcome | T | E | Allowed next step |
|---|---|---|---|
| **A: Public candidate** | PASS | PASS | deliver → plan → schedule (public) |
| **B: Internal pipeline pass** | PASS | FAIL or not assessed | stop at `produce`. Optionally `deliver` to R2 to prove delivery. **Do not schedule.** |
| **C: Pipeline defect** | FAIL | — | fix the root cause (a defect fix is allowed under the freeze), then re-run `produce` once |

Abstract visuals (see E3) make outcome **B** the expected result unless the owner explicitly accepts them for public use.

---

## Gate T: Technical acceptance (objective; every item has evidence)

Evidence source: the `produce` run's `record.json`, its step summary, and the commands listed below, run on the **downloaded artifact bytes**.

| # | Criterion | Pass condition | Evidence |
|---|---|---|---|
| T1 | Job validity | `job_spec validate` → `valid: true`; `content_qa` has no FAIL | step log |
| T2 | Genuine narration | Kokoro preflight `KOKORO_READY`; narration produced by Kokoro, not a fixture WAV; model hashes recorded | step summary (`sha256sum`, `pip freeze` lines) |
| T3 | Container/codec | 1080×1920, H.264 video, AAC audio, `media_verify` `ok: true` | `record.json` → `qa.technical` |
| T4 | Frame rate | ≥ 24 fps (target 30) | `qa.final_av.fps` |
| T5 | Duration | 50.0–60.0 s (no exception applies to this job) | `qa.duration_s` |
| T6 | Loudness (project standard) | integrated **−16 to −14 LUFS** | `qa.final_av.integrated_lufs`. **Note:** the code gate accepts −24 to −8, so check this value by hand |
| T7 | True peak | **≤ −1.0 dBTP** | not recorded by the code gate. Run: `ffmpeg -nostats -i video.mp4 -af ebur128=peak=true -f null - 2>&1 \| grep -A1 "True peak"` |
| T8 | Clipping | clipping fraction ≤ 0.001 | `qa.final_av.clipping_fraction` |
| T9 | Black / freeze | `black_frame_status` and `visual_motion_status` PASS | `qa.final_av` |
| T10 | Audio QA | `audio_qa.status` PASS (WARN goes to the reviewer; FAIL blocks): leading ≤ 1.0 s, trailing ≤ 2.5 s, longest gap ≤ 2.0 s, speech ratio ≥ 0.55, SNR ≥ 15 dB | `qa.audio_qa` |
| T11 | Captions in safe zone | `caption_safe_zone` PASS (renderer-placed, x ≥ 90, 420 ≤ y ≤ 1500) | `qa.final_av` |
| T12 | Scene timing | 7 scenes; each scene change lands on a narration pause (`scene_timing`, snap ≤ 0.9 s) | record `metrics`; spot-check in E5 |
| T13 | Integrity binding | `record.sha256` equals the SHA-256 of the downloaded `video.mp4` | `sha256sum video.mp4` |
| T14 | Resources measured | wall time, CPU, peak memory, file size, billed minutes recorded | step summary + Actions usage |
| T15 | Cost | run cost recorded and within the verified remaining budget | owner billing evidence |
| T16 | No side effects | `produce` used no secrets; no R2/Buffer call | workflow job env (produce has none) |

**T passes** only if T1–T13 all pass and T14–T16 are recorded. Any T-FAIL is outcome C: capture the exact error, then apply one fix and one re-run.

## Gate E: Editorial acceptance (named human, judgement)

A named reviewer watches **and listens** to the full video at least once with sound on a phone, within 48 h of `produce` (the artifact expires after 2 days).
Mark each item PASS, FAIL or ACCEPTED-WITH-NOTE.

| # | Criterion | Pass condition |
|---|---|---|
| E1 | Facts | Every script claim matches the signed fact-check. v2 job: peer-reviewed sources; "helps produce peroxide" phrasing replaced. No health, medical or purchase claim |
| E2 | Narration | Intelligible on the first listen; no mispronunciations ("glucose oxidase", "pH"); natural pace; no robotic artefacts that distract |
| E3 | **Visual relevance** | Visuals support the topic. **Current renderer: abstract geometric shapes; no honey, bees or tombs (0/7 related).** This is FAIL for public use unless the owner explicitly accepts abstract caption-led visuals for DAAS-Facts |
| E4 | Captions | Readable in ≤ 2 s at phone size; no spelling errors; never covers key content |
| E5 | Sync | Each caption is on screen while its sentence is spoken (± about 0.5 s judged by eye); no caption changes mid-sentence |
| E6 | Hook | First 3 s give a reason to keep watching (v2: "This jar of honey could still be safe to eat long after you are gone.") |
| E7 | Structure and retention | Clear question → three reasons → catch → payoff; no dead air; ending does not drag |
| E8 | Title / description / tags | Accurate, not clickbait; "almost never" hedge kept; AI-voice disclosure present |
| E9 | Brand and compliance | DAAS-Facts identity correct; original or generated assets only; YouTube "altered or synthetic content" disclosure (`isAiGenerated: true`) set |
| E10 | Channel fit | Would the owner be comfortable with this as the channel's latest public Short? |

**E passes** only if E1, E2, E4, E5, E8 and E9 pass, and E3 passes or is owner-ACCEPTED in writing. E6, E7 and E10 failures are recorded
as optimization notes; the owner decides whether they block.

Sign-off line (recorded in the `deliver` inputs `approved_by` / `approval_notes`):
`Reviewer: ______  Date: ______  Gate T: PASS/FAIL  Gate E: PASS/FAIL  Outcome: A / B / C  Visual decision (E3): ______`

## Decisions needed before `produce`
1. Job version: **v1** (original) or **v2.PROPOSED** (peer-reviewed sources, more precise mechanism; needs its own sign-off).
2. Intended outcome: **B (internal pipeline test, recommended with current visuals)** or **A (public)**. If A, the owner must pre-accept E3.
