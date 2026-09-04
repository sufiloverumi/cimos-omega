import pytest

from cimos_control.channel_dna import (
    CHANNEL_DNA,
    HookDiversityError,
    classify_hook_family,
    validate_channel_dna,
    validate_hook_diversity,
    validate_opening_pattern_diversity,
)


REGISTRY_CHANNEL_KEYS = (
    "DAAS-CLIPS",
    "DAAS-BUSINESS",
    "DAAS-STORIES",
    "DAAS-LUXURY",
    "DAAS-VLOGS",
    "DAAS-TECH",
    "DAAS-ANIMATIONS",
    "DAAS-PODCAST",
    "DAAS-FINANCE",
    "DAAS-SIDEHUSTLES",
    "DAAS-REVIEWS",
    "DAAS-FACTS",
    "DAAS-LIVE",
    "DAAS-REACTS",
    "DAAS-LIVE-MEDIA-GROUP",
)


def test_all_15_channels_have_distinct_creative_dna():
    assert set(CHANNEL_DNA) == set(REGISTRY_CHANNEL_KEYS)
    for channel_key in REGISTRY_CHANNEL_KEYS:
        dna = CHANNEL_DNA[channel_key]
        assert dna["genre"]
        assert len(dna["allowed_hook_families"]) >= 5
        assert dna["visual_language"]
        assert dna["audio_language"]
        assert dna["pace"]


def test_channel_dna_rejects_genre_mismatch():
    with pytest.raises(HookDiversityError, match="genre mismatch"):
        validate_channel_dna(
            "DAAS-FINANCE",
            genre="cinematic_animation",
            hook_family="mystery",
        )


def test_hook_classifier_distinguishes_major_opening_families():
    assert classify_hook_family("What if your phone is sharing this right now?") == "question"
    assert classify_hook_family("Stop doing this before you upload another file.") == "warning"
    assert classify_hook_family("This tiny robot had two percent battery left.") == "result_first"
    assert classify_hook_family("Most people think luxury means logos. It doesn't.") == "contrarian"


def test_same_hook_family_cannot_repeat_back_to_back_on_same_channel():
    recent = [
        {"hook": "What if your phone is sharing this right now?", "hook_family": "question"},
    ]
    with pytest.raises(HookDiversityError, match="hook family repeated"):
        validate_hook_diversity(
            "DAAS-TECH",
            "What if this setting is draining your battery?",
            recent,
        )


def test_near_duplicate_opening_is_rejected_even_when_words_change():
    recent = [
        {"hook": "Here are three privacy settings you should change today.", "hook_family": "list"},
    ]
    with pytest.raises(HookDiversityError, match="opening too similar"):
        validate_hook_diversity(
            "DAAS-BUSINESS",
            "Here are 3 privacy settings you need to change today.",
            recent,
        )


def test_diverse_hook_is_accepted_for_same_channel():
    recent = [
        {"hook": "Here are three privacy settings you should change today.", "hook_family": "list"},
        {"hook": "What if your AI assistant is storing client data?", "hook_family": "question"},
    ]
    result = validate_hook_diversity(
        "DAAS-BUSINESS",
        "One leaked spreadsheet can cost a small business more than the tool saves.",
        recent,
    )
    assert result["status"] == "PASS"
    assert result["hook_family"] not in {"list", "question"}


def test_repeated_first_visual_pattern_is_rejected():
    recent = [{"opening_visual_pattern": "slow_push_in_character", "opening_audio_pattern": "ambient_rise"}]
    with pytest.raises(HookDiversityError, match="visual opening pattern repeated"):
        validate_opening_pattern_diversity(
            "DAAS-ANIMATIONS",
            opening_visual_pattern="slow_push_in_character",
            opening_audio_pattern="power_down_hit",
            recent_openings=recent,
        )


def test_repeated_first_audio_pattern_is_rejected():
    recent = [{"opening_visual_pattern": "chart_number_punch", "opening_audio_pattern": "single_bass_hit"}]
    with pytest.raises(HookDiversityError, match="audio opening pattern repeated"):
        validate_opening_pattern_diversity(
            "DAAS-FINANCE",
            opening_visual_pattern="calculator_macro",
            opening_audio_pattern="single_bass_hit",
            recent_openings=recent,
        )


def test_distinct_visual_and_audio_opening_patterns_pass():
    recent = [{"opening_visual_pattern": "dashboard_zoom", "opening_audio_pattern": "ui_click_rise"}]
    result = validate_opening_pattern_diversity(
        "DAAS-BUSINESS",
        opening_visual_pattern="document_red_flag",
        opening_audio_pattern="paper_snap",
        recent_openings=recent,
    )
    assert result["status"] == "PASS"


def test_animation_and_finance_have_different_audio_visual_identity():
    animation = CHANNEL_DNA["DAAS-ANIMATIONS"]
    finance = CHANNEL_DNA["DAAS-FINANCE"]
    assert animation["visual_language"] != finance["visual_language"]
    assert animation["audio_language"] != finance["audio_language"]
