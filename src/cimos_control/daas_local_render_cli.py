"""Isolated DAAS adapter; preserves existing renderer QA and stages locally."""
import os
from pathlib import Path
from . import render_cli
from .durable_control import DurableOutbox

ALLOWED = {"DAAS-Luxury", "DAAS-Tech", "DAAS-Finance", "DAAS-Business", "DAAS-Facts", "The Money Systems", "The-Money-Systems"}

def main():
    root = os.environ["CIMOS_DURABLE_OUTBOX_DIR"]
    job = render_cli.load_job_from_environment()
    if job.channel_key not in ALLOWED or not job.vnext_required:
        raise ValueError("DAAS six-channel certified production only")
    outbox = DurableOutbox(Path(root))
    original = render_cli._post_completion
    keys = ("CIMOS_RENDER_COMPLETE_URL", "CIMOS_RENDER_SHARED_SECRET")
    previous = {key: os.environ.get(key) for key in keys}
    def stage_only(url, secret, metadata, file_path):
        if (metadata.get("status"), metadata.get("final_av_qa_status"), metadata.get("vnext_certified")) != ("READY", "FINAL_AV_QA_PASS", True):
            raise RuntimeError("Render did not pass production certification")
        from .youtube_direct import certified_metadata
        certified_metadata(metadata)
        outbox.stage(metadata, file_path)
    try:
        render_cli._post_completion = stage_only
        os.environ[keys[0]] = "local-stage-only"
        os.environ[keys[1]] = "local-stage-only"
        return render_cli.main()
    finally:
        render_cli._post_completion = original
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

if __name__ == "__main__":
    raise SystemExit(main())
