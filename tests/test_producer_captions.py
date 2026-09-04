import pytest

from cimos_control.producer_captions import CaptionPlanError, build_caption_plan
from cimos_control.producer_profiles import resolve_producer_profile


def test_caption_plan_is_short_timed_safe_and_channel_styled():
    p=resolve_producer_profile("DAAS-BUSINESS")
    plan=build_caption_plan(profile=p, segments=(
        {"start_seconds":0.0,"end_seconds":2.0,"text":"Protect customer data first"},
        {"start_seconds":2.0,"end_seconds":4.0,"text":"Then restrict approved AI tools"},
    ))
    assert plan.style==p.caption_style
    assert plan.safe_zone=="PASS"
    assert plan.sync_coverage==1.0


def test_caption_over_eight_words_fails():
    p=resolve_producer_profile("DAAS-FACTS")
    with pytest.raises(CaptionPlanError, match="8 words"):
        build_caption_plan(profile=p, segments=({"start_seconds":0,"end_seconds":2,"text":"This caption has far too many words for a short mobile screen"},))


def test_overlapping_or_invalid_timing_fails():
    p=resolve_producer_profile("DAAS-FACTS")
    with pytest.raises(CaptionPlanError, match="overlap"):
        build_caption_plan(profile=p, segments=(
            {"start_seconds":0,"end_seconds":3,"text":"First fact"},
            {"start_seconds":2,"end_seconds":4,"text":"Second fact"},
        ))


def test_channel_caption_styles_differ():
    business=build_caption_plan(profile=resolve_producer_profile("DAAS-BUSINESS"), segments=({"start_seconds":0,"end_seconds":2,"text":"Workflow risk"},))
    luxury=build_caption_plan(profile=resolve_producer_profile("DAAS-LUXURY"), segments=({"start_seconds":0,"end_seconds":2,"text":"Material detail"},))
    assert business.style != luxury.style
