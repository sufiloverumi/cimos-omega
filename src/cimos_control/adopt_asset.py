"""Bring a RECOVERED video (e.g. a Drive file) into the normal approve -> deliver -> schedule path, checksum-bound.

  python -m cimos_control.adopt_asset --file drive_copies/001_llc_vs_s_corp_v2.mp4 --expect-md5 72cc0d2b... --channel DAAS-BUSINESS \
      --content-id BIZ-20261128-901 --title "..." --description "..." --out adopted/BIZ-20261128-901 [--duration-exception policy/duration_exception_62s.json]

The original is only READ (a byte-identical copy goes into --out). The record starts at HOLD_EDITORIAL_REVIEW; `produce_one approve` then binds the
human's approval to the file's sha256, and delivery refuses any file whose bytes changed since approval.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import channel_registry as cr
from .av_checks import EXC_VERDICT, _digests, run_checks
from .job_spec import REGISTRY
from .recovery_controller import atomic_write_json

OK_VERDICTS = ("ELIGIBLE_FOR_EDITORIAL_REVIEW", EXC_VERDICT)


def adopt(src: Path, out: Path, *, channel_key: str, content_id: str, title: str, description: str, expect_md5: str | None,
          exception: dict | None = None, today: str | None = None, registry: dict | None = None) -> dict:
    src, out = Path(src), Path(out)
    reg = registry or cr.load_registry(REGISTRY)
    ch = next((c for c in reg["channels"] if c["channel_key"] == channel_key), None)
    if not ch:
        raise ValueError("UNKNOWN_CHANNEL")
    if not content_id.startswith(ch["id_prefix"] + "-"):
        raise ValueError(f"CONTENT_ID_PREFIX want {ch['id_prefix']}-")
    d = _digests(src)
    if expect_md5 and d["md5"] != expect_md5.lower():
        raise ValueError(f"MD5_MISMATCH expected {expect_md5} got {d['md5']}")
    rec_path = out / "record.json"
    if rec_path.exists():
        raise FileExistsError(f"REFUSING_TO_OVERWRITE {rec_path}")
    out.mkdir(parents=True, exist_ok=True)
    dst = out / "video.mp4"
    shutil.copyfile(src, dst)                                   # copy; the original is never opened for writing
    if _digests(dst) != d:
        raise RuntimeError("COPY_NOT_BYTE_IDENTICAL")
    qa = run_checks(dst, duration_exception=exception, today=today)
    status = "HOLD_EDITORIAL_REVIEW" if qa["verdict"] in OK_VERDICTS else "FAILED_QA"
    rec = {"schema": 1, "content_id": content_id, "channel_key": channel_key, "title": title, "description": description, "file": "video.mp4",
           "sha256": d["sha256"], "bytes": dst.stat().st_size, "duration_s": qa.get("duration_s"),
           "qa": {"verdict": qa["verdict"], "final_av": qa.get("final_av"), "technical": qa["technical"], "duration_s": qa.get("duration_s"),
                  "duration_exception": qa.get("duration_exception")},
           "narration": {"source": "adopted"}, "status": status, "editorial": {"approved": False}, "delivery": None,
           "created_at": datetime.now(timezone.utc).isoformat(), "source_filename": src.name, "source_md5": d["md5"],
           "spec": {"is_fixture": False, "adopted_from": src.name}}
    atomic_write_json(rec_path, rec)
    return {"status": status, "record": str(rec_path), "verdict": qa["verdict"], "sha256": d["sha256"]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    for k in ("file", "channel", "content-id", "title", "description", "out"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--expect-md5"); ap.add_argument("--duration-exception")
    a = ap.parse_args(argv)
    exc = json.loads(Path(a.duration_exception).read_text()) if a.duration_exception else None
    r = adopt(Path(a.file), Path(a.out), channel_key=a.channel, content_id=a.content_id, title=a.title, description=a.description, expect_md5=a.expect_md5, exception=exc)
    print(json.dumps(r, indent=2)); return 0 if r["status"] == "HOLD_EDITORIAL_REVIEW" else 2


if __name__ == "__main__":
    sys.exit(main())
