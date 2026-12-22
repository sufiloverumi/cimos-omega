"""One automated audiovisual gate: technical conformity (media_verify) + production AV QA (final_av)."""
from __future__ import annotations

import json
from pathlib import Path

import subprocess

from .final_av import _measure_clipping_fraction, _measure_fps, analyze_final_av, final_av_gate, parse_integrated_lufs
from .local_render import probe_output
from .media_verify import verify


def fast_final_av(path: Path, evidence, *, caption_safe_zone: str, duration_window: tuple[float, float] = (50.0, 60.0)) -> dict:
    """Same result as final_av.analyze_final_av, but black/freeze/loudness come from ONE decode pass."""
    scan = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vf",
                           "blackdetect=d=0.50:pix_th=0.10,freezedetect=n=-60dB:d=2", "-af", "ebur128=peak=true", "-f", "null", "-"],
                          check=True, capture_output=True, text=True).stderr
    fps, lufs, clip = _measure_fps(path), parse_integrated_lufs(scan), _measure_clipping_fraction(path)
    black = "FAIL" if "black_start:" in scan else "PASS"
    motion = "FAIL" if "freeze_start:" in scan else "PASS"
    integrity = "PASS" if evidence.passed else "FAIL"
    caption = "PASS" if str(caption_safe_zone).upper() == "PASS" else "FAIL"
    status = final_av_gate(fps=fps, integrated_lufs=lufs, clipping_fraction=clip, black_frame_status=black, visual_motion_status=motion,
                           caption_safe_zone=caption, media_integrity_status=integrity, duration_seconds=evidence.duration_seconds,
                           width=evidence.width, height=evidence.height, min_duration_s=duration_window[0], max_duration_s=duration_window[1])
    return {"final_av_qa_status": status, "fps": round(fps, 3), "integrated_lufs": round(lufs, 2), "clipping_fraction": round(clip, 8),
            "caption_safe_zone": caption, "visual_motion_status": motion, "black_frame_status": black, "media_integrity_status": integrity}


EXC_VERDICT = "ELIGIBLE_FOR_EDITORIAL_REVIEW_DURATION_EXCEPTION"


def _digests(path: Path) -> dict:
    import hashlib
    m, h = hashlib.md5(), hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            m.update(b); h.update(b)
    return {"md5": m.hexdigest(), "sha256": h.hexdigest()}


def load_duration_exception(path: Path) -> dict:
    return json.loads(Path(path).read_text())


def duration_exception_problems(exc: dict, path: Path, duration_s: float, today: str) -> list[str]:
    """Empty list = this exact file may use the exception. Scope is DURATION ONLY; every other gate component still applies."""
    p = []
    if exc.get("schema") != 1 or exc.get("scope") != "DURATION_ONLY":
        p.append("EXCEPTION_SCOPE_NOT_DURATION_ONLY")
    if not str(exc.get("approved_by", "")).strip() or not str(exc.get("approved_at", "")).strip():
        p.append("EXCEPTION_NOT_APPROVED_BY_OWNER")
    if str(exc.get("expires", "")) < today:
        p.append("EXCEPTION_EXPIRED")
    if not 60.0 < duration_s <= float(exc.get("max_duration_s", 0)):
        p.append(f"DURATION_{duration_s:.2f}_NOT_IN_EXCEPTION_RANGE")
    d = _digests(path)
    if not any(x.get("md5") == d["md5"] or x.get("sha256") == d["sha256"] for x in exc.get("applies_to", [])):
        p.append("FILE_NOT_LISTED_IN_EXCEPTION")
    return p


def run_checks(path: Path, *, caption_safe_zone: str = "PASS", fast: bool = True, duration_exception: dict | None = None, today: str | None = None,
               audio_gate: bool = True, narration: Path | None = None, duration_window: tuple[float, float] = (50.0, 60.0)) -> dict:
    """caption_safe_zone must come from the renderer that placed captions; default PASS only for renderers that guarantee it.
    narration: the voice track before music. The narration gate then measures the voice itself, because an audible beat between
    words is not background noise; the finished mix must still contain sound."""
    tech = verify(path)
    out = {"file": path.name, "technical": tech, "final_av": None, "verdict": "HOLD"}
    if not tech["ok"]:
        out["verdict"] = "FAIL_TECHNICAL"
        return out
    ev = probe_output(path)
    gate = fast_final_av if fast else analyze_final_av
    out["final_av"] = gate(path, ev, caption_safe_zone=caption_safe_zone, duration_window=duration_window)
    out["duration_s"] = round(ev.duration_seconds, 2)
    ok = out["final_av"]["final_av_qa_status"] == "FINAL_AV_QA_PASS"
    # Automated PASS never replaces editorial review: it only makes a file eligible for it.
    out["verdict"] = "ELIGIBLE_FOR_EDITORIAL_REVIEW" if ok else "FAIL_FINAL_AV"
    if not ok and duration_exception is not None:
        # Narrow exception: re-evaluate the SAME gate with duration clamped to the limit. Any other failing component still fails.
        fa = out["final_av"]
        again = final_av_gate(fps=fa["fps"], integrated_lufs=fa["integrated_lufs"], clipping_fraction=fa["clipping_fraction"], black_frame_status=fa["black_frame_status"],
                              visual_motion_status=fa["visual_motion_status"], caption_safe_zone=fa["caption_safe_zone"], media_integrity_status=fa["media_integrity_status"],
                              duration_seconds=min(ev.duration_seconds, 60.0), width=ev.width, height=ev.height)
        from datetime import date
        probs = duration_exception_problems(duration_exception, path, ev.duration_seconds, today or date.today().isoformat())
        out["duration_exception"] = {"applied": again == "FINAL_AV_QA_PASS" and not probs, "problems": probs, "only_duration_failed": again == "FINAL_AV_QA_PASS"}
        if again == "FINAL_AV_QA_PASS" and not probs:
            out["verdict"] = EXC_VERDICT
    if audio_gate and out["verdict"] in ("ELIGIBLE_FOR_EDITORIAL_REVIEW", EXC_VERDICT):
        # Narration track: leading/trailing silence, speech ratio, gaps, noise floor. FAIL blocks; WARN goes to the reviewer.
        from .audio_qa import analyze as audio_analyze
        out["audio_qa"] = audio_analyze(narration or path)
        if narration is not None:
            mixed = audio_analyze(path)["metrics"]
            out["audio_qa"] = {**out["audio_qa"], "measured_on": "narration", "mix": mixed}
            if mixed.get("no_audio"):
                out["audio_qa"]["status"] = "FAIL"; out["audio_qa"]["reasons"] = [*out["audio_qa"].get("reasons", []), "MIX_HAS_NO_AUDIO"]
        if out["audio_qa"]["status"] == "FAIL":
            out["verdict"] = "FAIL_AUDIO_QA"
    return out
