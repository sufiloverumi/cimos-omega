"""OMEGA Cinematic production: narration per scene, music, thumbnail, QA gate and the CLI.

  python -m cimos_control.cinema validate  --story S.json
  python -m cimos_control.cinema feasibility --story S.json --out DIR [--scenes N]   # no Kokoro: estimated timing, music only
  python -m cimos_control.cinema produce   --story S.json --out DIR                  # Kokoro per scene (GitHub Actions)
  python -m cimos_control.cinema thumbnail --story S.json --out thumb.png
  python -m cimos_control.cinema qa --video V.mp4 [--narrated]

No publishing happens here: output goes to joint editorial review (owner decision 2026-12-08).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from .. import music_bed
from ..scene_diagrams import font
from . import render as rd
from . import storyboard as sbm
from .character import STYLES, Figure, POSES

SR = 24000
LONGFORM_GATE = {"width": 1920, "height": 1080, "fps": 30.0, "codec": "h264", "min_s": 450, "max_s": 598,
                 "lufs": (-16.5, -13.5), "true_peak_max": -1.0, "max_black_s": 0.5, "max_freeze_s": 2.0, "max_silence_s": 1.5}


# ---------- audio ----------
def _wav_seconds(p: Path) -> float:
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def narrate_scenes(sb: dict, work: Path, synth=None) -> tuple[Path, list[float]]:
    """Kokoro per scene -> exact per-scene durations; scenes joined with 0.25 s gaps (pad counted in duration)."""
    from ..local_media import synthesize_voice
    synth = synth or synthesize_voice
    work.mkdir(parents=True, exist_ok=True)
    parts, durs = [], []
    for s in sb["scenes"]:
        p = work / f"{s['id']}.wav"
        if not (p.is_file() and p.stat().st_size > 1000):   # resume: a crash or retry never re-narrates finished scenes
            tmp = p.with_suffix(".part.wav")
            synth(s["text"], tmp, sb["channel_key"])
            tmp.replace(p)                                    # atomic: a half-written file is never mistaken for done
        parts.append(p)
        durs.append(round(_wav_seconds(p) + 0.25, 3))
    lst = work / "concat.txt"
    gap = work / "gap.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", "0.25", str(gap)], check=True)
    lst.write_text("".join(f"file '{p.resolve()}'\nfile '{gap.resolve()}'\n" for p in parts))
    voice = work / "voice.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-ar", str(SR), "-ac", "1", str(voice)], check=True)
    return voice, durs


def music_only(channel_key: str, seconds: float, out: Path, seed: str) -> Path:
    st, _meta = music_bed.synthesize(channel_key, seconds, seed)
    music_bed.write_wav(out, st)
    return out


def normalize_audio(src: Path, out: Path, *, lufs: float = -15.0, tp: float = -1.5, lra: float = 11.0) -> dict:
    """Two-pass EBU R128 loudnorm (linear) to the long-form target: integrated `lufs`, true peak <= `tp` dBTP."""
    probe = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af",
                            f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", probe.stderr, re.S)
    if not m:
        raise RuntimeError("LOUDNORM_MEASURE_FAILED")
    j = json.loads(m.group(0))
    af = (f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:linear=true:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af", af, "-ar", "48000", str(out)], check=True)
    return {"before_lufs": float(j["input_i"]), "before_tp": float(j["input_tp"]), "target_lufs": lufs, "target_tp": tp}


# ---------- thumbnail ----------
def thumbnail(sb: dict, out: Path) -> Path:
    """1280x720: character in the locked style, a <=4-word claim and one number; original art only."""
    st = STYLES[sb["channel_key"]]
    th = sb["thumbnail"]
    W, H = 1280, 720
    im = Image.new("RGB", (W, H), (250, 247, 240))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(250, 247, 240))
    d.polygon([(470, 0), (W, 0), (W, H), (360, H)], fill=st.accent)   # wider text panel: legible at 168 px
    Figure(st, scale=1.55).draw(d, 210, 690, POSES[th.get("pose", "point")], expression=th.get("expression", "surprised"), time_s=1.0)
    claim = th["claim"].upper().split()
    half = (len(claim) + 1) // 2
    lines = [" ".join(claim[:half]), " ".join(claim[half:])] if len(claim) >= 2 else [" ".join(claim)]
    X = 500                                        # text column (was 600): bigger claim at small sizes
    maxw = W - X - 40
    size = 150
    while size > 56 and max(d.textlength(ln, font=font(size, True)) for ln in lines) > maxw:
        size -= 6
    f = font(size, True)
    y = 60
    for ln in lines:
        d.text((X, y), ln, font=f, fill=(255, 255, 255), stroke_width=7, stroke_fill=st.ink)
        y += size + 16
    if th.get("number"):
        ns = 150
        while ns > 60 and d.textlength(th["number"], font=font(ns, True)) > maxw - 70:
            ns -= 6
        nf = font(ns, True)
        tw = d.textlength(th["number"], font=nf)
        top = y + 30
        d.rounded_rectangle([X, top, X + tw + 60, top + ns + 50], radius=26, fill=(255, 255, 255), outline=st.ink, width=8)
        neg = th["number"].strip().startswith(("-", "−"))
        d.text((X + 30, top + 18), th["number"], font=nf, fill=(214, 69, 65) if neg else st.ink)
        if neg:                                        # down arrow reinforces the loss without words
            ax, ay = X + (tw + 60) / 2, top + ns + 80
            d.rectangle([ax - 22, ay, ax + 22, ay + 70], fill=(214, 69, 65))
            d.polygon([(ax - 60, ay + 70), (ax + 60, ay + 70), (ax, ay + 130)], fill=(214, 69, 65))
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, optimize=True)
    return out


# ---------- QA ----------
def _probe(video: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def _filter_log(video: Path, vf: str | None = None, af: str | None = None) -> str:
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(video)]
    cmd += (["-vf", vf] if vf else ["-vn"]) + (["-af", af] if af else ["-an"]) + ["-f", "null", "-"]
    return subprocess.run(cmd, capture_output=True, text=True).stderr


def qa(video: Path, narrated: bool) -> dict:
    g = LONGFORM_GATE
    info = _probe(video)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    num, den = map(int, v["r_frame_rate"].split("/"))
    dur = float(info["format"]["duration"])
    r = {"width": v["width"], "height": v["height"], "codec": v["codec_name"], "fps": round(num / den, 3),
         "duration_s": round(dur, 2), "bytes": int(info["format"]["size"]), "audio": bool(a)}
    log = _filter_log(video, vf="blackdetect=d=0.2:pix_th=0.10,freezedetect=n=-60dB:d=2")
    r["black_segments_s"] = [float(x) for x in re.findall(r"black_duration:([\d.]+)", log)]
    r["freeze_segments_s"] = [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", log)]
    if a:
        lg = _filter_log(video, af="loudnorm=print_format=json")
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", lg, re.S)
        if m:
            j = json.loads(m.group(0))
            r["lufs"], r["true_peak"] = float(j["input_i"]), float(j["input_tp"])
        sl = _filter_log(video, af="silencedetect=n=-45dB:d=1.0")
        r["silences_s"] = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", sl)]
    fails = []
    if (r["width"], r["height"]) != (g["width"], g["height"]):
        fails.append("RESOLUTION")
    if r["codec"] != g["codec"]:
        fails.append("CODEC")
    if abs(r["fps"] - g["fps"]) > 0.01:
        fails.append("FPS")
    if max(r["black_segments_s"] or [0]) > g["max_black_s"]:
        fails.append("BLACK_FRAMES")
    if max(r["freeze_segments_s"] or [0]) > g["max_freeze_s"]:
        fails.append("FROZEN_FRAMES")
    if narrated:
        if not g["min_s"] <= dur <= g["max_s"]:
            fails.append("DURATION")
        if not a:
            fails.append("NO_AUDIO")
        else:
            if "lufs" not in r or not g["lufs"][0] <= r["lufs"] <= g["lufs"][1]:
                fails.append("LOUDNESS")
            if r.get("true_peak", 0) > g["true_peak_max"]:
                fails.append("TRUE_PEAK")
            if max(r.get("silences_s") or [0]) > g["max_silence_s"]:
                fails.append("SILENCE")
    r["fails"] = fails
    r["status"] = "PASS" if not fails else "FAIL"
    r["scope"] = "full (narrated)" if narrated else "video-only feasibility (audio gates run on the narrated render)"
    return r


# ---------- CLI ----------
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="cimos_control.cinema")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate"); v.add_argument("--story", required=True)
    f = sub.add_parser("feasibility"); f.add_argument("--story", required=True); f.add_argument("--out", required=True)
    f.add_argument("--scenes", type=int)
    pr = sub.add_parser("produce"); pr.add_argument("--story", required=True); pr.add_argument("--out", required=True)
    t = sub.add_parser("thumbnail"); t.add_argument("--story", required=True); t.add_argument("--out", required=True)
    q = sub.add_parser("qa"); q.add_argument("--video", required=True); q.add_argument("--narrated", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "qa":
        print(json.dumps(qa(Path(a.video), a.narrated), indent=1)); return 0
    sb = sbm.load(a.story)
    if a.cmd == "validate":
        probs = sbm.validate(sb)
        est = sbm.estimate_durations(sb)
        print(json.dumps({"problems": probs, "scenes": len(sb["scenes"]), "words": sbm.words(sbm.script(sb)),
                          "est_minutes": round(sum(est) / 60, 2), "chapters": sbm.chapter_lines(sbm.chapters(sb, est))}, indent=1))
        return 1 if probs else 0
    if a.cmd == "thumbnail":
        print(thumbnail(sb, Path(a.out))); return 0
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if a.cmd == "feasibility":
        durs = sbm.estimate_durations(sb)
        if a.scenes:
            durs = durs[: a.scenes]
        vid = out / "video.mp4"
        stats = rd.render(sb, durs, vid, limit_scenes=a.scenes)
        music = music_only(sb["channel_key"], sum(durs) + 1, out / "music.wav", sb["content_id"])
        final = out / "feasibility.mp4"
        rd.mux(vid, music, final)
        res = {"mode": "feasibility (estimated timing, music only, no narration)", "render": stats, "qa": qa(final, narrated=False)}
    else:
        voice, durs = narrate_scenes(sb, out / "voice")
        vid = out / "video.mp4"
        stats = rd.render(sb, durs, vid)
        mixed = out / "mix.wav"
        mres = music_bed.mix(voice, sb["channel_key"], mixed, seed=sb["content_id"], work=out / "mixwork")
        audio = mixed if mixed.is_file() else voice
        norm = normalize_audio(audio, out / "master.wav")          # long-form master: -15 LUFS, true peak <= -1.5 dBTP
        final = out / f"{sb['content_id']}.mp4"
        rd.mux(vid, out / "master.wav", final)
        res = {"mode": "produce", "render": stats, "music": mres, "loudness": norm, "durations": durs,
               "chapters": sbm.chapter_lines(sbm.chapters(sb, durs)), "qa": qa(final, narrated=True)}
    thumbnail(sb, out / "thumbnail.png")
    (out / "result.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    return 0 if res["qa"]["status"] == "PASS" else 2
