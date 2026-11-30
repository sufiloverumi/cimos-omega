# Fitting the seven HD videos into the 50-60 s gate without editing content

**Problem (measured from Drive metadata):** the `_v2` files are 1080x1920 but 61.999 s; the gate is 50-60 s. They are about 2 s over (3.3 %). The unsuffixed originals are 720x1280 and 77-86 s, so they fail resolution and length and are not the optimization source.

**Tool:** `python -m cimos_control.media_optimize --in <file>_v2.mp4 --out-dir optimized --gate` (ffmpeg/ffprobe only; no network, no cost).

| Case | What the tool does | What is preserved |
|---|---|---|
| Tail is both silent AND frozen (dead air) | cuts 0.6 s after the last narration/motion, 0.4 s audio fade | all narration, all motion, all captions |
| Tail has motion or narration (e.g. an end card or CTA) | does **not** cut. Retimes the whole video uniformly by k = duration/59.4 (about 1.044 for 62 s) with pitch-preserving `atempo` | every word, caption and cut keeps its relative position; nothing removed |
| k > 1.05, or already inside the gate | refuses; no output | everything (human decides) |

**Checks on every output (a failing output is renamed `.REJECTED.mp4`):** duration 50-60 s; audio and video stream lengths within 0.15 s; resolution unchanged; total narration seconds equal the original (scaled by k when retimed, within 3 %); optional repo `final_av` gate; the input file is hashed before and after and must be byte-identical. Output is always a new `<name>_opt.mp4`; an existing output is never overwritten.

**Honest limits**
* Verified on synthetic Shorts only (6 tests). I could not read the real Drive files, so which branch they take is unknown until run.
* A 4.4 % retime is usually imperceptible but is still a change to pacing: result status is `OPTIMIZED_NEEDS_EDITORIAL_REVIEW`. A person must listen/watch before approval.
* The tool cannot read burned-in caption text; sync is preserved by construction (uniform scaling), not by OCR.
* Originals are never touched. Alternative with zero edits: if you accept a 62 s Short (YouTube Shorts allow up to 3 minutes), the gate value is a repo policy, not a platform limit; changing it is your decision, not mine.

**Getting the bytes to a runner (needs one owner decision):** the sandbox cannot reach Drive. Options: (a) download the seven `_v2` files from Drive and attach them in the Claude chat; (b) temporarily set the seven files to "anyone with the link", let the runner fetch them (md5 in `drive_media_candidates_2026-11-27.json` verifies the bytes), then remove the link; (c) have ChatGPT run the tool where it can read Drive. I changed no sharing settings.
