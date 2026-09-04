from __future__ import annotations

import json
import subprocess
from pathlib import Path

from .render_contract import RenderEvidence, RenderJob


def _escape(text: str) -> str:
    return text.replace("'", "’").replace("\\", "\\\\").replace(":", "\\:").replace("%", "\\%").replace("\n", " ")


def build_local_asset_ffmpeg_command(job: RenderJob, voice_path: Path, output_path: Path, assets: dict[str, Path]) -> list[str]:
    scenes = job.scene_manifest
    if not scenes:
        raise ValueError("local render requires scenes")
    if "bgm" not in assets:
        raise ValueError("local render requires BGM")
    total_seconds = float(scenes[-1].get("end_seconds") or 56.0)
    command: list[str] = ["ffmpeg", "-y"]
    for index, scene in enumerate(scenes):
        path = assets.get(f"scene_{index}_visual")
        if path is None:
            raise ValueError(f"scene {index + 1} local visual is missing")
        duration = float(scene["end_seconds"]) - float(scene["start_seconds"])
        command += ["-loop", "1", "-framerate", "30", "-t", f"{duration:.3f}", "-i", str(path)]

    voice_index = len(scenes)
    bgm_index = voice_index + 1
    command += ["-i", str(voice_path), "-stream_loop", "-1", "-i", str(assets["bgm"])]

    sfx_inputs: list[tuple[int, int, float]] = []
    next_input = bgm_index + 1
    for index, scene in enumerate(scenes):
        path = assets.get(f"scene_{index}_sfx")
        if path is None:
            continue
        command += ["-i", str(path)]
        start_ms = int(round(float(scene["start_seconds"]) * 1000))
        duration = float(scene["end_seconds"]) - float(scene["start_seconds"])
        sfx_inputs.append((next_input, start_ms, duration))
        next_input += 1

    filters: list[str] = []
    visual_labels: list[str] = []
    for index, scene in enumerate(scenes):
        duration = float(scene["end_seconds"]) - float(scene["start_seconds"])
        caption = _escape(str(scene.get("caption", "")).strip())
        direction = 1 if index % 2 == 0 else -1
        filters.append(
            f"[{index}:v]scale=1220:2170:force_original_aspect_ratio=increase,crop=1080:1920,"
            f"zoompan=z='min(zoom+0.0016,1.13)':x='iw/2-(iw/zoom/2)+{direction}*18*sin(on/18)':"
            f"y='ih/2-(ih/zoom/2)+12*cos(on/21)':d=1:s=1080x1920:fps=30,"
            f"trim=duration={duration:.3f},setpts=PTS-STARTPTS,"
            "drawbox=x=70:y=90:w=940:h=8:color=white@0.25:t=fill,"
            f"drawbox=x=70:y=90:w={max(120, int(940*(index+1)/len(scenes)))}:h=8:color=white@0.9:t=fill,"
            "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
            f"text='{caption}':fontcolor=white:fontsize=58:x=(w-text_w)/2:y=h*0.74:"
            "box=1:boxcolor=black@0.52:boxborderw=22"
            f"[v{index}]"
        )
        visual_labels.append(f"[v{index}]")
    filters.append("".join(visual_labels) + f"concat=n={len(scenes)}:v=1:a=0,format=yuv420p[vout]")

    filters.append(f"[{voice_index}:a]apad=pad_dur={total_seconds:.3f},atrim=0:{total_seconds:.3f},asetpts=PTS-STARTPTS,volume=1.0[voice]")
    filters.append(f"[{bgm_index}:a]atrim=0:{total_seconds:.3f},asetpts=PTS-STARTPTS,volume=0.12[bgm]")
    labels = ["[voice]", "[bgm]"]
    for sfx_no, (input_index, start_ms, duration) in enumerate(sfx_inputs):
        label = f"sfx{sfx_no}"
        filters.append(
            f"[{input_index}:a]atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,volume=0.22,"
            f"adelay={start_ms}:all=1[{label}]"
        )
        labels.append(f"[{label}]")
    filters.append(
        "".join(labels)
        + f"amix=inputs={len(labels)}:duration=longest:normalize=0,"
        "highpass=f=55,alimiter=limit=0.94,loudnorm=I=-16:TP=-1.5:LRA=7[aout]"
    )
    command += [
        "-filter_complex", ";".join(filters), "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "19", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-t", f"{total_seconds:.3f}", "-movflags", "+faststart", str(output_path),
    ]
    return command


def probe_output(path: Path) -> RenderEvidence:
    completed = subprocess.run([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)
    ], check=True, capture_output=True, text=True)
    payload = json.loads(completed.stdout)
    streams = payload.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), {})
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    return RenderEvidence(
        width=int(video.get("width") or 0), height=int(video.get("height") or 0),
        video_codec=str(video.get("codec_name") or ""), audio_codec=str(audio.get("codec_name")) if audio else None,
        has_audio=audio is not None, duration_seconds=float(payload.get("format", {}).get("duration") or 0.0),
        file_size=path.stat().st_size if path.exists() else 0, output_path=str(path),
    )


def render_local_vnext(job: RenderJob, voice_path: Path, output_path: Path, assets: dict[str, Path]) -> RenderEvidence:
    subprocess.run(build_local_asset_ffmpeg_command(job, voice_path, output_path, assets), check=True)
    evidence = probe_output(output_path)
    if not evidence.passed:
        raise RuntimeError("local VNext render failed ffprobe QA")
    if not 50.0 <= evidence.duration_seconds <= 60.0:
        raise RuntimeError("local VNext render must be 50-60 seconds")
    return evidence
