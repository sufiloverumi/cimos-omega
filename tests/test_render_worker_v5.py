from dataclasses import replace
from pathlib import Path

from cimos_control.render_contract import RenderJob
from cimos_control.render_worker import build_ffmpeg_command


def _job() -> RenderJob:
    return RenderJob(
        content_id="v5-test",
        channel_key="DAAS-ANIMATIONS",
        voice_url="https://example.com/voice.mp3",
        script="Hook. Beat two. Beat three. Beat four.",
        scene_manifest=[
            {"text": "Hook", "kind": "orbit"},
            {"text": "Beat two", "kind": "alerts"},
            {"text": "Beat three", "kind": "chart"},
            {"text": "Beat four", "kind": "loop"},
        ],
        visual_profile={},
        title="V5 test",
        description="V5 renderer test",
        publish_slot="09:15",
        attempt=1,
        claim_token="test-claim",
    )


def test_v5_renderer_is_exact_vertical_short_and_uses_multiple_scene_inputs(tmp_path: Path):
    cmd = build_ffmpeg_command(_job(), tmp_path / "voice.mp3", tmp_path / "out.mp4")
    joined = " ".join(cmd)
    assert "1080x1920" in joined
    assert "-r 30" in joined
    assert "libx264" in joined
    assert "aac" in joined
    assert "xfade" in joined
    assert "drawbox=x=80:y=240:w=920:h=12" not in joined


def test_v5_renderer_uses_all_manifest_beats_not_only_first(tmp_path: Path):
    cmd = build_ffmpeg_command(_job(), tmp_path / "voice.mp3", tmp_path / "out.mp4")
    joined = " ".join(cmd)
    for text in ("Hook", "Beat two", "Beat three", "Beat four"):
        assert text in joined


def test_v5_renderer_forces_every_short_to_exactly_60_seconds(tmp_path: Path):
    cmd = build_ffmpeg_command(_job(), tmp_path / "voice.mp3", tmp_path / "out.mp4")
    joined = " ".join(cmd)
    assert "atrim=duration=60" in joined
    assert "apad" in joined
    assert "-t 60" in joined
    assert "-shortest" not in joined


def test_v5_renderer_normalizes_ascii_apostrophes_before_drawtext(tmp_path: Path):
    job = replace(_job(), scene_manifest=[{"text": "The robot's job stays the same"}])
    cmd = build_ffmpeg_command(job, tmp_path / "voice.mp3", tmp_path / "out.mp4")
    filter_complex = cmd[cmd.index("-filter_complex") + 1]
    assert "The robot’s job stays the same" in filter_complex
    assert "The robot\\'s job stays the same" not in filter_complex


def test_v5_renderer_has_visual_defaults_for_new_registry_channels(tmp_path: Path):
    for channel_key in ("DAAS-STORIES", "DAAS-VLOGS", "DAAS-TECH", "DAAS-PODCAST", "DAAS-FINANCE", "DAAS-SIDEHUSTLES", "DAAS-REVIEWS", "DAAS-FACTS", "DAAS-LIVE", "DAAS-REACTS"):
        job = replace(_job(), channel_key=channel_key)
        cmd = build_ffmpeg_command(job, tmp_path / "voice.mp3", tmp_path / f"{channel_key}.mp4")
        assert "1080x1920" in " ".join(cmd)
