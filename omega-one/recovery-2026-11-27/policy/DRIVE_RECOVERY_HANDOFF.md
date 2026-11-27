# Drive recovery handoff (ChatGPT's authorized route)  - no public sharing, no Drive edits
1. With the Drive connector, **download** (never move/rename/share/delete) the seven `_v2` files listed in `../drive_media_candidates_2026-11-27.json` (`assets[].drive_v2`). Keep the downloads as read-only originals; work on copies.
2. Verify md5 against that manifest. Mismatch = stop and report.
3. Owner activates the exception in a reviewed commit by filling `approved_by` and `approved_at` in `duration_exception_62s.json` (inactive while blank).
4. Full QA per file (technical + audiovisual, exception applied only for duration):
```
python - <<'PY'
import json,glob; from pathlib import Path; from cimos_control.av_checks import run_checks
exc=json.load(open("omega-one/recovery-2026-11-27/policy/duration_exception_62s.json"))
for f in sorted(glob.glob("drive_copies/*_v2.mp4")):
    r=run_checks(Path(f),duration_exception=exc,fast=False); print(Path(f).name,r["verdict"],r.get("duration_exception"),r["final_av"])
PY
```
   Expected verdict for a pass: `ELIGIBLE_FOR_EDITORIAL_REVIEW_DURATION_EXCEPTION`. Anything else = defect, report it; do not edit the file to force a pass.
5. Editorial review by a named human (watch and listen to the whole video; check captions against narration). Only then deliver (`produce_one deliver`-style R2 upload with byte read-back) and schedule through the pilot workflow phases.
6. The eight Buffer drafts stay untouched until a human decides how each draft's media relates to the Drive file (not yet verified).
