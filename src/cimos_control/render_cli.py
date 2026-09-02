from __future__ import annotations

import json
import mimetypes
import os
import secrets
import tempfile
import urllib.request
from dataclasses import asdict
from pathlib import Path

from .quality_contract import MANDATORY_GATES
from .quality_runtime import build_vnext_completion_quality
from .render_contract import RenderEvidence, RenderJob
from .render_worker import render_job
from .voice_qa import VoiceQAResult, analyze_voice_naturalness


def load_job_from_environment() -> RenderJob:
    raw = os.environ.get("CIMOS_RENDER_JOB_JSON")
    if not raw:
        raise RuntimeError("CIMOS_RENDER_JOB_JSON is required")
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("CIMOS_RENDER_JOB_JSON is invalid JSON") from exc
    return RenderJob.from_dict(payload)


def build_completion_metadata(
    job: RenderJob,
    evidence: RenderEvidence,
    voice_qa: VoiceQAResult | None = None,
) -> dict:
    metadata = {
        "content_id": job.content_id,
        "channel_key": job.channel_key,
        "publish_slot": job.publish_slot,
        "title": job.title,
        "description": job.description,
        "attempt": job.attempt,
        "claim_token": job.claim_token,
        "evidence": asdict(evidence),
    }
    if job.vnext_required:
        metadata.update(
            {
                "viewer_intent": job.viewer_intent,
                "seo_primary_query": job.seo_primary_query,
                "thumbnail_promise": job.thumbnail_promise,
            }
        )
    if job.monetization_type:
        metadata.update(
            {
                "monetization_type": job.monetization_type,
                "affiliate_provider": job.affiliate_provider,
                "affiliate_url": job.affiliate_url,
                "cta_variant": job.cta_variant,
                "affiliate_disclosure": job.affiliate_disclosure,
            }
        )
    metadata.update(build_vnext_completion_quality(job, evidence))
    if voice_qa is not None:
        metadata["acoustic_voice_qa"] = asdict(voice_qa)
        if job.vnext_required:
            gates = metadata["quality_gates"]
            gates["VOICE_QA"] = "PASS" if voice_qa.passed else "FAIL"
            metadata["vnext_certification_candidate"] = all(
                gates.get(gate) == "PASS" for gate in MANDATORY_GATES
            )
    return metadata


def _download(url: str, destination: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "CIMOS-Renderer/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response, destination.open("wb") as handle:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            handle.write(chunk)


def _multipart(metadata: dict, file_path: Path) -> tuple[bytes, str]:
    boundary = f"----CIMOS{secrets.token_hex(12)}"
    parts: list[bytes] = []
    meta_json = json.dumps(metadata, separators=(",", ":")).encode()
    parts.extend([
        f"--{boundary}\r\n".encode(),
        b'Content-Disposition: form-data; name="metadata"\r\n',
        b"Content-Type: application/json\r\n\r\n",
        meta_json,
        b"\r\n",
    ])
    mime = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    parts.extend([
        f"--{boundary}\r\n".encode(),
        f'Content-Disposition: form-data; name="file"; filename="{file_path.name}"\r\n'.encode(),
        f"Content-Type: {mime}\r\n\r\n".encode(),
        file_path.read_bytes(),
        b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ])
    return b"".join(parts), boundary


def _post_completion(url: str, secret: str, metadata: dict, file_path: Path) -> None:
    body, boundary = _multipart(metadata, file_path)
    request = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {secret}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "User-Agent": "CIMOS-Renderer/1.0",
        },
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        if response.status < 200 or response.status >= 300:
            raise RuntimeError(f"completion callback failed with HTTP {response.status}")


def main() -> int:
    job = load_job_from_environment()
    complete_url = os.environ.get("CIMOS_RENDER_COMPLETE_URL")
    shared_secret = os.environ.get("CIMOS_RENDER_SHARED_SECRET")
    if not complete_url:
        raise RuntimeError("CIMOS_RENDER_COMPLETE_URL is required")
    if not shared_secret:
        raise RuntimeError("CIMOS_RENDER_SHARED_SECRET is required")
    with tempfile.TemporaryDirectory(prefix="cimos-render-") as tmp:
        work = Path(tmp)
        voice_path = work / "voice-input.wav"
        output_path = work / f"{job.content_id}-attempt-{job.attempt}.mp4"
        _download(job.voice_url, voice_path)
        voice_qa = analyze_voice_naturalness(voice_path)
        evidence = render_job(job, voice_path, output_path)
        _post_completion(
            complete_url,
            shared_secret,
            build_completion_metadata(job, evidence, voice_qa),
            output_path,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
