from __future__ import annotations

import re
import subprocess
from pathlib import Path

import numpy as np

from .render_contract import RenderEvidence


def parse_fps(value: str) -> float:
    raw = str(value or "").strip()
    if not raw:
        return 0.0
    if "/" in raw:
        numerator, denominator = raw.split("/", 1)
        den = float(denominator)
        return float(numerator) / den if den else 0.0
    return float(raw)


def parse_integrated_lufs(stderr: str) -> float:
    matches = re.findall(r"\bI:\s*(-?\d+(?:\.\d+)?)\s+LUFS\b", stderr or "")
    if not matches:
        raise RuntimeError("unable to measure integrated LUFS")
    return float(matches[-1])


def final_av_gate(
    *,
    fps: float,
    integrated_lufs: float,
    clipping_fraction: float,
    black_frame_status: str,
    visual_motion_status: str,
    caption_safe_zone: str,
    media_integrity_status: str,
    duration_seconds: float,
    width: int,
    height: int,
    min_duration_s: float = 50.0,
    max_duration_s: float = 60.0,
) -> str:
    passed = (
        fps >= 24.0
        and -24.0 <= integrated_lufs <= -8.0
        and clipping_fraction <= 0.001
        and black_frame_status == "PASS"
        and visual_motion_status == "PASS"
        and caption_safe_zone == "PASS"
        and media_integrity_status == "PASS"
        and min_duration_s <= duration_seconds <= max_duration_s
        and width == 1080
        and height == 1920
    )
    return "FINAL_AV_QA_PASS" if passed else "FINAL_AV_QA_FAIL"


def _run_text(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, check=True, capture_output=True, text=True)


def _measure_fps(path: Path) -> float:
    completed = _run_text([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=avg_frame_rate", "-of", "default=nokey=1:noprint_wrappers=1",
        str(path),
    ])
    return parse_fps(completed.stdout.strip())


def _measure_lufs(path: Path) -> float:
    completed = _run_text([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
        "-filter_complex", "ebur128=peak=true", "-f", "null", "-",
    ])
    return parse_integrated_lufs(completed.stderr)


def _measure_clipping_fraction(path: Path) -> float:
    completed = subprocess.run([
        "ffmpeg", "-v", "error", "-i", str(path), "-vn",
        "-ac", "1", "-ar", "48000", "-f", "s16le", "-acodec", "pcm_s16le", "-",
    ], check=True, capture_output=True)
    samples = np.frombuffer(completed.stdout, dtype=np.int16)
    if samples.size == 0:
        return 1.0
    clipped = np.count_nonzero(np.abs(samples.astype(np.int32)) >= 32760)
    return float(clipped / samples.size)


def _black_frame_status(path: Path) -> str:
    completed = _run_text([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
        "-vf", "blackdetect=d=0.50:pix_th=0.10", "-an", "-f", "null", "-",
    ])
    return "FAIL" if "black_start:" in completed.stderr else "PASS"


def _visual_motion_status(path: Path) -> str:
    completed = _run_text([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
        "-vf", "freezedetect=n=-60dB:d=2", "-an", "-f", "null", "-",
    ])
    return "FAIL" if "freeze_start:" in completed.stderr else "PASS"


def analyze_final_av(path: Path, evidence: RenderEvidence, *, caption_safe_zone: str,
                     duration_window: tuple[float, float] = (50.0, 60.0)) -> dict[str, object]:
    fps = _measure_fps(path)
    integrated_lufs = _measure_lufs(path)
    clipping_fraction = _measure_clipping_fraction(path)
    black_frame_status = _black_frame_status(path)
    visual_motion_status = _visual_motion_status(path)
    media_integrity_status = "PASS" if evidence.passed else "FAIL"
    caption_status = "PASS" if str(caption_safe_zone).upper() == "PASS" else "FAIL"
    final_status = final_av_gate(
        fps=fps,
        integrated_lufs=integrated_lufs,
        clipping_fraction=clipping_fraction,
        black_frame_status=black_frame_status,
        visual_motion_status=visual_motion_status,
        caption_safe_zone=caption_status,
        media_integrity_status=media_integrity_status,
        duration_seconds=evidence.duration_seconds,
        width=evidence.width,
        height=evidence.height,
        min_duration_s=duration_window[0],
        max_duration_s=duration_window[1],
    )
    return {
        "final_av_qa_status": final_status,
        "fps": round(fps, 3),
        "integrated_lufs": round(integrated_lufs, 2),
        "clipping_fraction": round(clipping_fraction, 8),
        "caption_safe_zone": caption_status,
        "visual_motion_status": visual_motion_status,
        "black_frame_status": black_frame_status,
        "media_integrity_status": media_integrity_status,
    }
