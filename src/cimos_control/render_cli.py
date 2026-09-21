from __future__ import annotations

import json
import mimetypes
import os
import secrets
import tempfile
import urllib.request
from dataclasses import asdict
from pathlib import Path

from .final_av import analyze_final_av
from .human_value_ip import validate_human_value_ip
from .local_media import (
    generate_scene_image,
    is_local_generated_uri,
    run_synthesis_command,
    synthesize_bgm_command,
    synthesize_sfx_command,
    synthesize_voice,
)
from .local_render import render_local_vnext
from .quality_contract import MANDATORY_GATES, QUALITY_STANDARD
from .quality_runtime import build_vnext_completion_quality
from .render_contract import RenderEvidence, RenderJob
from .render_worker import render_job
from .voice_qa import VoiceQAResult, analyze_voice_naturalness
from .youtube_policy import determine_youtube_ai_disclosure_required, validate_youtube_policy


def _truth(value: object) -> str:
    return "TRUE" if value is True else "FALSE"


def _enforce_compliance_payload(payload: dict) -> dict:
    if payload.get("quality_standard") != QUALITY_STANDARD:
        return payload
    policy_raw = payload.get("youtube_policy_evidence")
    human_raw = payload.get("human_value_ip_evidence")
    if not isinstance(policy_raw, dict):
        raise RuntimeError("youtube_policy_evidence is required for VNext jobs")
    if not isinstance(human_raw, dict):
        raise RuntimeError("human_value_ip_evidence is required for VNext jobs")
    raw_quality = payload.get("quality_evidence")
    if not isinstance(raw_quality, dict):
        raise RuntimeError("quality_evidence is required for VNext jobs")

    policy_gates = validate_youtube_policy(policy_raw)
    human_gates = validate_human_value_ip(human_raw)
    merged = dict(raw_quality)
    merged.update(policy_gates)
    merged.update(human_gates)
    disclosure_required = determine_youtube_ai_disclosure_required(policy_raw)
    merged.update({
        "AI_DISCLOSURE_REQUIRED": _truth(disclosure_required),
        "AI_DISCLOSURE_DECISION": str(policy_raw.get("ai_disclosure_decision", "")).strip().upper(),
        "REALISTIC_AI_OR_ALTERATION": _truth(bool(policy_raw.get("realistic_ai_or_alteration"))),
        "PAID_OR_SPONSORED": _truth(bool(human_raw.get("paid_or_sponsored"))),
        "HUMAN_REVIEW_RECORDED": _truth(bool(human_raw.get("human_review_recorded"))),
        "EDITING_VARIATION_SCORE": str(human_raw.get("editing_variation_score", "")),
        "IP_RIGHTS_BASIS": str(human_raw.get("ip_rights_basis", "")).strip().upper(),
        "LIKENESS_CONSENT": _truth(bool(human_raw.get("likeness_consent"))),
    })
    normalized = dict(payload)
    normalized["quality_evidence"] = merged
    return normalized


def load_job_from_environment() -> RenderJob:
    raw = os.environ.get("CIMOS_RENDER_JOB_JSON")
    if not raw:
        raise RuntimeError("CIMOS_RENDER_JOB_JSON is required")
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("CIMOS_RENDER_JOB_JSON is invalid JSON") from exc
    if not isinstance(payload, dict):
        raise RuntimeError("CIMOS_RENDER_JOB_JSON must decode to an object")
    return RenderJob.from_dict(_enforce_compliance_payload(payload))


def _animation_completion_metadata(job: RenderJob) -> dict:
    scenes = job.scene_manifest
    visual_count = sum(1 for scene in scenes if str(scene.get("visual_url", "")).strip())
    motion_pass = bool(scenes) and all(str(scene.get("motion_status", "")).strip().upper() == "PASS" for scene in scenes)
    coverage = visual_count / len(scenes) if scenes else 0.0
    return {
        "animation_story_visual_status": job.story_visual_status or "FAIL",
        "voice_caption_sync_status": job.sync_status or "FAIL",
        "bgm_status": job.bgm_status or "FAIL",
        "sfx_status": job.sfx_status or "FAIL",
        "scene_asset_coverage": round(coverage, 4),
        "animation_motion_status": "PASS" if motion_pass else "FAIL",
        "series_segmentation_status": "PASS" if len(job.script.split()) <= 150 and job.part_number and job.parts_total else "FAIL",
        "story_part_label": f"Part {job.part_number}/{job.parts_total}" if job.part_number and job.parts_total else "",
        "series_id": job.series_id,
    }


def _policy_completion_metadata(job: RenderJob) -> dict:
    q = job.quality_evidence or {}
    disclosure_required = q.get("AI_DISCLOSURE_REQUIRED") == "TRUE"
    return {
        "youtube_authenticity_qa_status": q.get("YOUTUBE_AUTHENTICITY_QA", "FAIL"),
        "reuse_transformation_qa_status": q.get("REUSE_TRANSFORMATION_QA", "FAIL"),
        "ai_disclosure_qa_status": q.get("AI_DISCLOSURE_QA", "FAIL"),
        "misleading_content_qa_status": q.get("MISLEADING_CONTENT_QA", "FAIL"),
        "mass_production_qa_status": q.get("MASS_PRODUCTION_QA", "FAIL"),
        "human_value_qa_status": q.get("HUMAN_VALUE_QA", "FAIL"),
        "ip_qa_status": q.get("IP_QA", "FAIL"),
        "likeness_qa_status": q.get("LIKENESS_QA", "FAIL"),
        "commercial_disclosure_qa_status": q.get("COMMERCIAL_DISCLOSURE_QA", "FAIL"),
        "contains_synthetic_media": disclosure_required,
        "realistic_ai_or_alteration": q.get("REALISTIC_AI_OR_ALTERATION", "FALSE"),
        "ai_disclosure_decision": q.get("AI_DISCLOSURE_DECISION", ""),
        "paid_or_sponsored": q.get("PAID_OR_SPONSORED", "FALSE"),
        "human_review_recorded": q.get("HUMAN_REVIEW_RECORDED", "FALSE"),
        "editing_variation_score": q.get("EDITING_VARIATION_SCORE", ""),
        "ip_rights_basis": q.get("IP_RIGHTS_BASIS", ""),
        "likeness_consent": q.get("LIKENESS_CONSENT", "FALSE"),
    }


def build_completion_metadata(job: RenderJob, evidence: RenderEvidence, voice_qa: VoiceQAResult | None = None) -> dict:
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
        metadata.update({
            "viewer_intent": job.viewer_intent,
            "seo_primary_query": job.seo_primary_query,
            "thumbnail_promise": job.thumbnail_promise,
            "scene_manifest": job.scene_manifest,
        })
        metadata.update(_policy_completion_metadata(job))
        if job.channel_genre:
            metadata.update({
                "channel_genre": job.channel_genre,
                "hook_text": job.hook,
                "hook_family": job.hook_family,
                "hook_similarity_max": job.hook_similarity_max,
                "recent_hook_lookback_count": job.recent_hook_lookback_count,
                "channel_dna_qa_status": "PASS",
                "hook_diversity_qa_status": job.hook_diversity_status or "FAIL",
                "opening_visual_pattern": job.opening_visual_pattern,
                "opening_audio_pattern": job.opening_audio_pattern,
                "opening_uniqueness_status": job.opening_uniqueness_status or "FAIL",
            })
    if job.monetization_type:
        metadata.update({
            "monetization_type": job.monetization_type,
            "affiliate_provider": job.affiliate_provider,
            "affiliate_url": job.affiliate_url,
            "cta_variant": job.cta_variant,
            "affiliate_disclosure": job.affiliate_disclosure,
        })
    if job.is_animation:
        metadata.update(_animation_completion_metadata(job))
    metadata.update(build_vnext_completion_quality(job, evidence))
    if voice_qa is not None:
        metadata["acoustic_voice_qa"] = asdict(voice_qa)
        metadata["voice_naturalness_status"] = "PASS" if voice_qa.passed else "FAIL"
        if job.vnext_required:
            gates = metadata["quality_gates"]
            gates["VOICE_QA"] = "PASS" if voice_qa.passed else "FAIL"
            metadata["vnext_certification_candidate"] = all(gates.get(gate) == "PASS" for gate in MANDATORY_GATES)
    if job.vnext_required:
        metadata["vnext_certified"] = False
        metadata["status"] = "HOLD_QUALITY"
    return metadata


def certify_completion_metadata(metadata: dict) -> dict:
    result = dict(metadata)
    gates = result.get("quality_gates", {})
    certified = (
        result.get("quality_standard") == QUALITY_STANDARD
        and all(gates.get(gate) == "PASS" for gate in MANDATORY_GATES)
        and result.get("final_av_qa_status") == "FINAL_AV_QA_PASS"
    )
    result["vnext_certified"] = certified
    result["status"] = "READY" if certified else "HOLD_QUALITY"
    return result


def _download(url: str, destination: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "CIMOS-Renderer/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response, destination.open("wb") as handle:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            handle.write(chunk)


def _materialize_voice(job: RenderJob, work: Path) -> Path:
    path = work / "voice-input.wav"
    if is_local_generated_uri(job.voice_url):
        synthesize_voice(job.script, path, job.channel_key)
    else:
        _download(job.voice_url, path)
    return path


def _materialize_assets(job: RenderJob, work: Path) -> dict[str, Path]:
    assets: dict[str, Path] = {}
    total_seconds = float(job.scene_manifest[-1].get("end_seconds") or 56.0) if job.scene_manifest else 56.0
    bgm_path = work / "bgm-input.wav"
    if job.bgm_url and not is_local_generated_uri(job.bgm_url):
        _download(job.bgm_url, bgm_path)
    else:
        run_synthesis_command(synthesize_bgm_command(bgm_path, total_seconds, job.channel_key))
    assets["bgm"] = bgm_path

    for index, scene in enumerate(job.scene_manifest):
        visual_url = str(scene.get("visual_url", "")).strip()
        if visual_url:
            visual_path = work / f"scene-{index:02d}.png"
            if is_local_generated_uri(visual_url):
                intent = str(scene.get("visual_intent") or scene.get("caption") or job.hook or job.title)
                generate_scene_image(job.channel_key, intent, index, visual_path)
            else:
                visual_path = work / f"scene-{index:02d}-external"
                _download(visual_url, visual_path)
            assets[f"scene_{index}_visual"] = visual_path
        sfx_url = str(scene.get("sfx_url", "")).strip()
        if sfx_url:
            sfx_path = work / f"scene-{index:02d}-sfx.wav"
            if is_local_generated_uri(sfx_url):
                cue = str(scene.get("sfx_cue") or scene.get("caption") or "transition")
                run_synthesis_command(synthesize_sfx_command(sfx_path, cue))
            else:
                _download(sfx_url, sfx_path)
            assets[f"scene_{index}_sfx"] = sfx_path
    return assets


def _multipart(metadata: dict, file_path: Path) -> tuple[bytes, str]:
    boundary = f"----CIMOS{secrets.token_hex(12)}"
    parts: list[bytes] = []
    meta_json = json.dumps(metadata, separators=(",", ":")).encode()
    parts.extend([f"--{boundary}\r\n".encode(), b'Content-Disposition: form-data; name="metadata"\r\n', b"Content-Type: application/json\r\n\r\n", meta_json, b"\r\n"])
    mime = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    parts.extend([f"--{boundary}\r\n".encode(), f'Content-Disposition: form-data; name="file"; filename="{file_path.name}"\r\n'.encode(), f"Content-Type: {mime}\r\n\r\n".encode(), file_path.read_bytes(), b"\r\n", f"--{boundary}--\r\n".encode()])
    return b"".join(parts), boundary


def _post_completion(url: str, secret: str, metadata: dict, file_path: Path) -> None:
    body, boundary = _multipart(metadata, file_path)
    request = urllib.request.Request(url, data=body, method="POST", headers={"Authorization": f"Bearer {secret}", "Content-Type": f"multipart/form-data; boundary={boundary}", "User-Agent": "CIMOS-Renderer/1.0"})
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
        voice_path = _materialize_voice(job, work)
        output_path = work / f"{job.content_id}-attempt-{job.attempt}.mp4"
        assets = _materialize_assets(job, work)
        voice_qa = analyze_voice_naturalness(voice_path, min_duration_seconds=35.0)
        local_images = bool(job.scene_manifest) and all(
            str(scene.get("visual_type", "")).lower() == "image" and f"scene_{index}_visual" in assets
            for index, scene in enumerate(job.scene_manifest)
        )
        if job.vnext_required and local_images:
            evidence = render_local_vnext(job, voice_path, output_path, assets)
        else:
            evidence = render_job(job, voice_path, output_path, animation_assets=assets if job.is_animation else None)
        metadata = build_completion_metadata(job, evidence, voice_qa)
        metadata.update(analyze_final_av(
            output_path,
            evidence,
            caption_safe_zone=metadata.get("quality_gates", {}).get("CAPTION_QA", "FAIL"),
        ))
        if job.vnext_required:
            # Production publication evidence must describe the media that was actually rendered.
            # Local generation is Kokoro-only and fails before rendering if its approved runtime is absent.
            metadata["tts_engine"] = "kokoro" if is_local_generated_uri(job.voice_url) else "external-neural"
            metadata["caption_status"] = str(metadata.get("caption_safe_zone", "FAIL")).upper()
            metadata["audio_mix_status"] = "PASS" if (
                metadata.get("final_av_qa_status") == "FINAL_AV_QA_PASS"
                and bool(evidence.has_audio)
                and float(metadata.get("clipping_fraction", 1.0)) <= 0.001
                and -24.0 <= float(metadata.get("integrated_lufs", -99.0)) <= -8.0
            ) else "FAIL"
            from .quality_recovery import evaluate_scene_manifest
            metadata.update(evaluate_scene_manifest(job.scene_manifest))
            metadata = certify_completion_metadata(metadata)
        _post_completion(complete_url, shared_secret, metadata, output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
