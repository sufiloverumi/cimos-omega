import pytest

from cimos_control.portfolio_content import (
    CONTENT_CLASSES,
    PortfolioPolicyError,
    channel_daily_plan,
    staggered_slot_minutes,
    validate_content_item,
)


def test_content_classes_cover_short_and_community_formats():
    assert CONTENT_CLASSES == ("SHORT", "COMMUNITY_TEXT", "COMMUNITY_IMAGE", "POLL")


def test_channel_plan_does_not_force_every_format_every_day():
    plan = channel_daily_plan("DAAS-ANIMATIONS")
    assert 1 <= plan["SHORT"]["max_per_day"] <= 3
    assert plan["POLL"]["max_per_day"] <= 1
    assert plan["COMMUNITY_IMAGE"]["max_per_day"] <= 1
    assert plan["COMMUNITY_TEXT"]["max_per_day"] <= 1


def test_15_channels_are_staggered_inside_each_window():
    offsets = [staggered_slot_minutes(i, 15) for i in range(15)]
    assert len(set(offsets)) == 15
    assert min(offsets) >= 0
    assert max(offsets) <= 44


def test_short_can_be_native_auto_publish_but_community_is_handoff():
    short = validate_content_item({
        "channel_key": "DAAS-TECH", "content_class": "SHORT", "qa_status": "PASS",
        "channel_dna_status": "PASS", "duplicate_status": "PASS", "platform_path": "YOUTUBE_API"
    })
    assert short["publish_state"] == "READY_TO_SCHEDULE"

    poll = validate_content_item({
        "channel_key": "DAAS-TECH", "content_class": "POLL", "qa_status": "PASS",
        "channel_dna_status": "PASS", "duplicate_status": "PASS", "platform_path": "YOUTUBE_STUDIO_NATIVE"
    })
    assert poll["publish_state"] == "READY_FOR_NATIVE_POST"


def test_community_item_cannot_claim_api_auto_publish():
    with pytest.raises(PortfolioPolicyError, match="community publishing"):
        validate_content_item({
            "channel_key": "DAAS-FACTS", "content_class": "COMMUNITY_TEXT", "qa_status": "PASS",
            "channel_dna_status": "PASS", "duplicate_status": "PASS", "platform_path": "YOUTUBE_API"
        })


def test_quality_or_duplicate_failure_holds_every_format():
    result = validate_content_item({
        "channel_key": "DAAS-FINANCE", "content_class": "POLL", "qa_status": "FAIL",
        "channel_dna_status": "PASS", "duplicate_status": "PASS", "platform_path": "YOUTUBE_STUDIO_NATIVE"
    })
    assert result["publish_state"] == "HOLD_QUALITY"
