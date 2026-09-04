import pytest

from cimos_control.producer_profiles import resolve_producer_profile
from cimos_control.producer_storyboard import StoryboardError, build_storyboard


def _animation_scenes():
    scenes=[]
    for i in range(10):
        scenes.append({
            "start_seconds":i*5.5,"end_seconds":(i+1)*5.5,"caption":f"Beat {i+1}",
            "visual_intent":f"Miko performs story action {i+1}","asset_type":"video",
            "asset":{"asset_id":f"scene-{i+1}","rights_basis":"GENERATED","source":"internal","commercial_use":True},
            "motion_treatment":"camera move + character action","sfx_cue":"servo_hit" if i<7 else "",
            "visual_match_score":0.92,
        })
    return scenes


def test_animation_storyboard_requires_real_story_scenes_and_provenance():
    board=build_storyboard(resolve_producer_profile("DAAS-ANIMATIONS"), _animation_scenes())
    assert len(board.scenes)==10
    assert board.scene_asset_coverage==1.0
    assert board.sfx_coverage>=0.6
    assert all(scene.visual_match_score>=0.75 for scene in board.scenes)


def test_low_visual_match_score_is_blocked():
    scenes=_animation_scenes(); scenes[2]["visual_match_score"]=0.31
    with pytest.raises(StoryboardError, match="visual match"):
        build_storyboard(resolve_producer_profile("DAAS-ANIMATIONS"), scenes)


def test_text_card_fallback_is_blocked():
    scenes=_animation_scenes(); scenes[0]["asset_type"]="text_card"
    with pytest.raises(StoryboardError, match="text-card"):
        build_storyboard(resolve_producer_profile("DAAS-ANIMATIONS"), scenes)


def test_animation_requires_six_or_more_scenes():
    with pytest.raises(StoryboardError, match="at least 6"):
        build_storyboard(resolve_producer_profile("DAAS-ANIMATIONS"), _animation_scenes()[:5])


def test_animation_requires_sixty_percent_sfx_coverage():
    scenes=_animation_scenes()
    for scene in scenes: scene["sfx_cue"]=""
    with pytest.raises(StoryboardError, match="60%"):
        build_storyboard(resolve_producer_profile("DAAS-ANIMATIONS"), scenes)


def test_captions_are_short_and_timeline_contiguous():
    scenes=_animation_scenes(); scenes[3]["caption"]="this caption contains far more than eight words and must fail now"
    with pytest.raises(StoryboardError, match="8 words"):
        build_storyboard(resolve_producer_profile("DAAS-ANIMATIONS"), scenes)
    scenes=_animation_scenes(); scenes[4]["start_seconds"] += 2
    with pytest.raises(StoryboardError, match="contiguous"):
        build_storyboard(resolve_producer_profile("DAAS-ANIMATIONS"), scenes)
