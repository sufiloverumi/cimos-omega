from cimos_control.av_render_v2 import (
    build_ass_captions_v2,
    chunk_caption,
    music_note_plan,
    validate_voice_tempo_ratio,
)


def test_caption_chunks_are_short_dynamic_phrases():
    chunks = chunk_caption("Atmospheric turbulence bends starlight differently every moment", words_per_chunk=4)
    assert chunks == [
        "Atmospheric turbulence bends",
        "starlight differently every",
        "moment",
    ]
    assert max(len(chunk.split()) for chunk in chunks) <= 4
    assert max(len(chunk) for chunk in chunks) <= 32


def test_caption_chunks_split_long_four_word_phrase_before_safe_zone_overflow():
    chunks = chunk_caption(
        "microgravity makes astronauts appear weightless while orbit continues",
        words_per_chunk=4,
    )
    assert all(len(chunk.split()) <= 4 for chunk in chunks)
    assert all(len(chunk) <= 32 for chunk in chunks)
    assert " ".join(chunks) == "microgravity makes astronauts appear weightless while orbit continues"


def test_ass_captions_use_native_vertical_video_coordinates_and_safe_zone():
    ass = build_ass_captions_v2([("0:00:00.00", "0:00:01.50", "Readable caption")])
    assert "PlayResX: 1080" in ass
    assert "PlayResY: 1920" in ass
    assert "Style: Caption,DejaVu Sans,54" in ass
    assert ",2,90,90,300," in ass
    assert "Dialogue: 0,0:00:00.00,0:00:01.50,Caption,,0,0,0,,Readable caption" in ass


def test_ass_captions_preserve_safe_explicit_two_line_break():
    ass = build_ass_captions_v2([
        ("0:00:00.00", "0:00:01.50", "small-business eligibility\nif adopted.")
    ])
    assert "small-business eligibility\\Nif adopted." in ass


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
