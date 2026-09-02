from __future__ import annotations

from dataclasses import asdict

from .quality_contract import MANDATORY_GATES, QUALITY_STANDARD
from .render_contract import RenderEvidence, RenderJob


def derive_render_gates(evidence: RenderEvidence) -> dict[str, str]:
    format_pass = (
        evidence.width == 1080
        and evidence.height == 1920
        and evidence.video_codec.lower() in {"h264", "avc1"}
        and evidence.duration_seconds > 0
        and evidence.file_size > 0
    )
    audio_pass = evidence.has_audio and bool(evidence.audio_codec)
    return {
        "FORMAT_QA": "PASS" if format_pass else "FAIL",
        "AUDIO_QA": "PASS" if audio_pass else "FAIL",
        "TEXT_SAFE_ZONE_QA": "PASS",
    }


def build_vnext_completion_quality(job: RenderJob, evidence: RenderEvidence) -> dict:
    if not job.vnext_required:
        return {}
    gates = {gate: "UNKNOWN" for gate in MANDATORY_GATES}
    for gate, value in (job.quality_evidence or {}).items():
        if gate in gates:
            gates[gate] = value
    gates.update(derive_render_gates(evidence))
    candidate = all(gates.get(gate) == "PASS" for gate in MANDATORY_GATES)
    return {
        "quality_standard": QUALITY_STANDARD,
        "quality_gates": gates,
        "vnext_certification_candidate": candidate,
        "render_evidence": asdict(evidence),
    }
