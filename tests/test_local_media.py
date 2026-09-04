from pathlib import Path

from cimos_control.local_media import (
    is_local_generated_uri,
    scene_palette,
    synthesize_bgm_command,
    synthesize_sfx_command,
)


def test_local_generated_uri_detection():
    assert is_local_generated_uri("localgen://voice/abc") is True
    assert is_local_generated_uri("https://example.com/a.wav") is False


def test_scene_palette_is_deterministic_and_channel_specific():
    a = scene_palette("DAAS-BUSINESS", "organized workflow", 1)
    b = scene_palette("DAAS-BUSINESS", "organized workflow", 1)
    c = scene_palette("DAAS-LUXURY", "organized workflow", 1)
    assert a == b
    assert a != c
    assert len(a) == 3


def test_bgm_and_sfx_are_synthesized_locally(tmp_path: Path):
    bgm = tmp_path / "bgm.wav"
    sfx = tmp_path / "sfx.wav"
    bgm_cmd = synthesize_bgm_command(bgm, 56.0, "DAAS-BUSINESS")
    sfx_cmd = synthesize_sfx_command(sfx, "ui confirmation")
    assert bgm_cmd[0] == "ffmpeg"
    assert sfx_cmd[0] == "ffmpeg"
    assert str(bgm) == bgm_cmd[-1]
    assert str(sfx) == sfx_cmd[-1]
    assert "sine=" in " ".join(bgm_cmd)
    assert "sine=" in " ".join(sfx_cmd)
