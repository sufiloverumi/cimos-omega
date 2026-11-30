#!/usr/bin/env python3
"""Offline technical AV preflight. Never grants editorial or publishing approval."""
import argparse
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

def command(args):
    p = subprocess.run(args, capture_output=True, text=True, timeout=180)
    if p.returncode:
        raise RuntimeError((p.stderr or p.stdout)[-1200:])
    return p

def fingerprint(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()

def inspect(path):
    probe = json.loads(command(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)]).stdout)
    video = [s for s in probe.get("streams",[]) if s.get("codec_type")=="video"]
    audio = [s for s in probe.get("streams",[]) if s.get("codec_type")=="audio"]
    problems=[]
    if len(video)!=1 or len(audio)!=1:
        problems.append("requires exactly one video and one audio stream")
    if video:
        v=video[0]
        for key,expected in (("codec_name","h264"),("width",1080),("height",1920)):
            if v.get(key)!=expected: problems.append(f"{key}: expected {expected}, got {v.get(key)}")
        if v.get("sample_aspect_ratio") != "1:1":
            problems.append("sample aspect ratio must be 1:1")
        rate=v.get("avg_frame_rate","0/1")
        try:
            n,d=map(int,rate.split("/"))
            if d==0 or abs(n/d-30)>0.01: problems.append("frame rate must be 30fps")
        except (ValueError,ZeroDivisionError):
            problems.append("invalid frame rate")
    if video:
        if video[0].get("pix_fmt") not in ("yuv420p",):
            problems.append("video pixel format must be yuv420p for mobile compatibility")
    try:
        duration = float(probe.get("format", {}).get("duration", 0))
        if not (math.isfinite(duration) and 0 < duration <= 180):
            problems.append("video duration must be greater than zero and at most 180 seconds")
    except (ValueError, TypeError):
        problems.append("invalid video duration")
    if audio and audio[0].get("codec_name")!="aac":
        problems.append("audio must be AAC")
    # loudnorm analysis uses a full decode; do not treat absence of measurements as success.
    p=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",str(path),"-vn","-af",
        "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json","-f","null","-"],
        capture_output=True,text=True,timeout=600)
    if p.returncode: problems.append("audio loudness analysis failed")
    import re
    matches=re.findall(r'\{\s*"input_i".*?\}',p.stderr,re.S)
    measurements={}
    if matches:
        try:
            measurements=json.loads(matches[-1])
            integrated=float(measurements["input_i"])
            peak=float(measurements["input_tp"])
            if not math.isfinite(integrated) or not math.isfinite(peak):
                problems.append("non-finite loudness measurements")
            else:
                if not (-19<=integrated<=-12): problems.append("integrated loudness outside -19 to -12 LUFS")
                if peak > -1: problems.append("true peak exceeds -1 dBTP")
        except (ValueError,KeyError,TypeError):
            problems.append("invalid loudness measurements")
    else: problems.append("missing loudness measurements")
    return {"file":str(path),"sha256":fingerprint(path),"bytes":Path(path).stat().st_size,
            "technical_pass":not problems,"problems":problems,
            "measurements":measurements,"editorial_approved":False,
            "mobile_preview_approved":False,"caption_safe_zone_approved":False,
            "publish_authorized":False}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("mp4",type=Path)
    args=parser.parse_args()
    if not args.mp4.is_file(): parser.error("MP4 not found")
    try: result=inspect(args.mp4)
    except (RuntimeError,subprocess.TimeoutExpired,OSError,ValueError) as exc:
        result={"technical_pass":False,"error":str(exc),"publish_authorized":False}
    print(json.dumps(result,indent=2))
    return 0 if result["technical_pass"] else 1

if __name__=="__main__": sys.exit(main())
