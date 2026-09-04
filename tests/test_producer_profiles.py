import pytest

from cimos_control.producer_profiles import CANONICAL_PRODUCER_CHANNELS, resolve_producer_profile


EXPECTED = {
    "DAAS-CLIPS":"satisfying_visual_clips",
    "DAAS-BUSINESS":"small_business_systems",
    "DAAS-STORIES":"cinematic_storytelling",
    "DAAS-LUXURY":"premium_luxury",
    "DAAS-VLOGS":"first_person_vlog",
    "DAAS-TECH":"technology_explainers",
    "DAAS-ANIMATIONS":"cinematic_animation",
    "DAAS-PODCAST":"podcast_insight",
    "DAAS-FINANCE":"personal_finance_education",
    "DAAS-SIDEHUSTLES":"side_hustle_education",
    "DAAS-REVIEWS":"product_reviews",
    "DAAS-FACTS":"curiosity_facts",
    "DAAS-LIVE":"live_event_energy",
    "DAAS-REACTS":"reaction_commentary",
    "DAAS-LIVE-MEDIA-GROUP":"creator_media_business",
}


def test_exactly_15_canonical_profiles_exist():
    assert set(CANONICAL_PRODUCER_CHANNELS) == set(EXPECTED)
    assert len(CANONICAL_PRODUCER_CHANNELS) == 15


def test_profiles_match_expected_genres_and_have_complete_distinct_dna():
    visual_grammars=set(); script_structures=set(); packaging_styles=set()
    for channel_key, genre in EXPECTED.items():
        p=resolve_producer_profile(channel_key)
        assert p.channel_key==channel_key
        assert p.genre==genre
        assert p.script_structure
        assert p.visual_grammar
        assert p.audio_grammar
        assert p.caption_style
        assert p.packaging_style
        assert p.allowed_hook_families
        assert p.max_shorts_per_day in {1,2,3}
        visual_grammars.add(p.visual_grammar)
        script_structures.add(p.script_structure)
        packaging_styles.add(p.packaging_style)
    assert len(visual_grammars) >= 10
    assert len(script_structures) >= 10
    assert len(packaging_styles) >= 10


def test_unknown_channel_fails_closed():
    with pytest.raises(ValueError, match="unknown producer channel"):
        resolve_producer_profile("UNKNOWN")
