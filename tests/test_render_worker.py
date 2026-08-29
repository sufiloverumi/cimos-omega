import json
from pathlib import Path

from cimos_control.render_contract import RenderJob
from cimos_control.render_worker import build_ffmpeg_command, parse_ffprobe_json


def _job(channel_key="DAAS-BUSINESS"):
    return RenderJob.from_dict({
        "content_id": "P2-RENDER-001",
        "channel_key": channel_key,
        "voice_url": "https://example.com/voice.wav",
        "script": "Check app permissions today.",
        "scene_manifest": [{"text": "Check app permissions"}],
        "visual_profile": {"background": "#08111f", "foreground": "#ffffff"},
        "title": "Privacy Settings",
        "description": "Practical privacy tips.",
        "publish_slot": "09:15",
        "attempt": 1,
        "claim_token": "claim-abc",
    })


def test_ffmpeg_command_enforces_vertical_h264_aac_output():
    cmd = build_ffmpeg_command(_job(), Path("voice.wav"), Path("final.mp4"))
    joined = " ".join(cmd)
    assert cmd[0] == "ffmpeg"
    assert "scale=1080:1920" in joined
    assert "libx264" in cmd
    assert "aac" in cmd
    assert "30" in cmd
    assert "-shortest" in cmd


def test_channel_profile_changes_visual_filter():
    business = " ".join(build_ffmpeg_command(_job("DAAS-BUSINESS"), Path("voice.wav"), Path("final.mp4")))
    luxury = " ".join(build_ffmpeg_command(_job("DAAS-LUXURY"), Path("voice.wav"), Path("final.mp4")))
    assert business != luxury


def test_parse_ffprobe_json_extracts_required_evidence(tmp_path):
    output = tmp_path / "final.mp4"
    output.write_bytes(b"x" * 128)
    payload = {
        "streams": [
            {"codec_type": "video", "codec_name": "h264", "width": 1080, "height": 1920},
            {"codec_type": "audio", "codec_name": "aac"},
        ],
        "format": {"duration": "56.5"},
    }
    evidence = parse_ffprobe_json(json.dumps(payload), output)
    assert evidence.passed
    assert evidence.duration_seconds == 56.5
