import pytest

from cimos_control.producer_audio import AudioPlanError, build_audio_plan
from cimos_control.producer_profiles import resolve_producer_profile


def test_audio_plan_requires_layering_and_unique_opening_pattern():
    p=resolve_producer_profile("DAAS-TECH")
    plan=build_audio_plan(profile=p, voice_style="expressive conversational technical narrator", bgm_ref="generated://tech-bed-01", sfx_cues=("ui_click","data_swoosh"), opening_audio_pattern="boot_chime_hit", recent_audio_patterns=("alert_ping",))
    assert plan.bgm_ref
    assert len(plan.sfx_cues)>=1
    assert plan.opening_audio_pattern=="boot_chime_hit"


def test_repeated_opening_audio_pattern_fails():
    p=resolve_producer_profile("DAAS-TECH")
    with pytest.raises(AudioPlanError, match="opening audio pattern repeated"):
        build_audio_plan(profile=p, voice_style="expressive narrator", bgm_ref="generated://bed", sfx_cues=("click",), opening_audio_pattern="alert_ping", recent_audio_patterns=("alert_ping",))


def test_missing_bgm_or_sfx_layering_fails_for_standard_short():
    p=resolve_producer_profile("DAAS-BUSINESS")
    with pytest.raises(AudioPlanError, match="BGM"):
        build_audio_plan(profile=p, voice_style="expressive narrator", bgm_ref="", sfx_cues=("click",), opening_audio_pattern="paper_snap", recent_audio_patterns=())
    with pytest.raises(AudioPlanError, match="SFX"):
        build_audio_plan(profile=p, voice_style="expressive narrator", bgm_ref="generated://bed", sfx_cues=(), opening_audio_pattern="paper_snap", recent_audio_patterns=())


def test_cloned_real_person_voice_requires_consent():
    p=resolve_producer_profile("DAAS-FACTS")
    with pytest.raises(AudioPlanError, match="consent"):
        build_audio_plan(profile=p, voice_style="expressive cloned voice", bgm_ref="generated://bed", sfx_cues=("hit",), opening_audio_pattern="fact_sting", recent_audio_patterns=(), cloned_or_real_person_voice=True, voice_consent=False)
