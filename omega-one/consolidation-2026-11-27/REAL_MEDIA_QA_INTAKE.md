# Real-media QA intake (seven recovered videos + repaired LLC file)

Purpose: when ChatGPT or the owner attaches the real files to a Claude session, run QA on the **exact bytes** with no
re-encoding, no regeneration and no external side effects. All steps are read-only on the originals (`adopt` copies them).

## What to attach
- The 7 Drive files named in `policy/duration_exception_62s.json` (`001_…_v2.mp4` … `008_dscr_loan_explained_v2.mp4`).
- The repaired LLC file, plus a note on what was repaired and with which tool.
- Optional: the media currently attached to each Buffer draft (to prove or disprove "Drive file = draft file").

## Steps Claude runs (commands are exact; all from the repo root, `PYTHONPATH=src`)
1. **Integrity and duplicates:** `python -m cimos_control.media_verify FILES…`. Records SHA-256 and codecs, and flags byte-identical duplicates.
2. **Checksum match to the manifest:** compare each file's MD5 with `applies_to[].md5` in the exception policy. A mismatch means the file is not the one the exception was prepared for.
3. **Full QA per file** (technical + final AV + audio QA; the exception is passed so its diagnostics show, but it stays inactive):
   `python -c "import json,sys;from pathlib import Path;from cimos_control.av_checks import run_checks,load_duration_exception as L;e=L(Path('omega-one/recovery-2026-11-27/policy/duration_exception_62s.json'));print(json.dumps(run_checks(Path(sys.argv[1]),duration_exception=e),indent=2))" FILE`
   Expected for an untouched 62 s file: verdict `FAIL_FINAL_AV` with `only_duration_failed: true` and `problems: ["EXCEPTION_NOT_APPROVED_BY_OWNER"]`. An extra `FILE_NOT_LISTED_IN_EXCEPTION` means the bytes differ from the manifest MD5 (verified in a dry run on a synthetic file). That is a correct pending state, not a defect.
4. **Project-standard loudness and true peak** (the code gate is wider): `ffmpeg -nostats -i FILE -af ebur128=peak=true -f null -`, then record `I:` (LUFS) and the `Peak:` line under `True peak:` (reported in dBFS; read it as dBTP).
5. **Contact sheet for the editor** (one image per file, no re-encode of the file itself): `ffmpeg -i FILE -vf "fps=1/6,scale=270:-1,tile=4x3" -frames:v 1 FILE.sheet.png`.
6. **Repaired LLC:** same steps 1–5. Its MD5 will not match the policy entry, so it fails closed. If it passes everything except duration, prepare (but do not approve) a new `applies_to` entry with its MD5 and SHA-256 for the owner to sign.

## Output (one table, committed as evidence)
| file | sha256 | md5 = policy? | duration | LUFS | dBTP | audio_qa | final_av components | verdict | disposition |

Dispositions: `READY_FOR_EDITORIAL` (only the duration exception is pending), `NEEDS_REPAIR (<component>)`, `DUPLICATE`, or `REJECT`.

## Not done in this step
No upload, no Buffer change, no draft replacement, no exception approval, no merge. Reconciliation of Drive bytes against the Buffer
draft media is a separate, read-only step that needs ChatGPT's Buffer access.
