from pathlib import Path

from cimos_control.local_media import (
    build_voice_segments,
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


def test_local_voice_uses_sentence_level_pitch_and_rate_variation():
    script = (
        "What happens when the lights go out? "
        "A small machine rolls toward the final battery. "
        "Then the warning turns red. "
        "It has one choice left. "
        "By sunrise, the room is alive again."
    )
    segments = build_voice_segments(script, "DAAS-STORIES")
    assert len(segments) >= 4
    pitches = {segment[1] for segment in segments}
    speeds = {segment[2] for segment in segments}
    assert len(pitches) >= 3
    assert len(speeds) >= 3
    assert max(pitches) - min(pitches) >= 30
    assert max(speeds) - min(speeds) >= 18
    assert all(30 <= pitch <= 75 for _, pitch, _ in segments)
    assert all(125 <= speed <= 180 for _, _, speed in segments)
