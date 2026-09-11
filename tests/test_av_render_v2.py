from cimos_control.av_render_v2 import chunk_caption, validate_voice_tempo_ratio, music_note_plan


def test_caption_chunks_are_short_dynamic_phrases():
    chunks = chunk_caption("Atmospheric turbulence bends starlight differently every moment", words_per_chunk=4)
    assert chunks == [
        "Atmospheric turbulence bends starlight",
        "differently every moment",
    ]
    assert max(len(chunk.split()) for chunk in chunks) <= 4


def test_voice_tempo_ratio_rejects_more_than_ten_percent_stretch():
    assert validate_voice_tempo_ratio(1.08) == 1.08
    try:
        validate_voice_tempo_ratio(1.12)
    except ValueError as exc:
        assert "VOICE_TEMPO_STRETCH_EXCESSIVE" in str(exc)
    else:
        raise AssertionError("expected tempo rejection")


def test_music_plan_is_multi_note_not_single_frequency_drone():
    plan = music_note_plan(55.0)
    frequencies = {round(event[2], 2) for event in plan}
    assert len(plan) >= 12
    assert len(frequencies) >= 6
    assert all(event[1] > event[0] for event in plan)
