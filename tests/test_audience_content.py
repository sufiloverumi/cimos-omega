import pytest

from cimos_control.audience_content import (
    AudienceContentError,
    advance_audience_status,
    parse_audience_content,
)


def valid_post() -> dict:
    return {
        "audience_content_id": "AUD-DAAS-BIZ-001",
        "channel_key": "DAAS-BUSINESS",
        "content_type": "COMMUNITY_POST",
        "body": "What is the one AI workflow you want to simplify this week?",
        "source_refs": ["original-editorial"],
    }


def passing_qa() -> dict:
    return {
        "rights_qa": "PASS",
        "policy_qa": "PASS",
        "brand_qa": "PASS",
        "approval_status": "APPROVED",
    }


def test_poll_requires_two_to_four_unique_options() -> None:
    payload = valid_post() | {
        "content_type": "POLL",
        "poll_options": ["Planning"],
    }
    with pytest.raises(AudienceContentError, match="poll_options"):
        parse_audience_content(payload)


def test_image_post_requires_a_rights_safe_asset_reference() -> None:
    payload = valid_post() | {"content_type": "IMAGE_POST"}
    with pytest.raises(AudienceContentError, match="image_asset_ref"):
        parse_audience_content(payload)


def test_unapproved_content_cannot_reach_studio_ready() -> None:
    with pytest.raises(AudienceContentError, match="approval_status"):
        advance_audience_status(
            "APPROVED",
            passing_qa() | {"approval_status": "PENDING"},
        )


def test_passing_qa_can_move_to_studio_ready() -> None:
    assert advance_audience_status("APPROVED", passing_qa()) == "STUDIO_READY"
