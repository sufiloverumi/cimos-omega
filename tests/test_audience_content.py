import pytest

from cimos_control.audience_content import AudienceContentError, parse_audience_content


def valid_post() -> dict:
    return {
        "audience_content_id": "AUD-DAAS-BIZ-001",
        "channel_key": "DAAS-BUSINESS",
        "content_type": "COMMUNITY_POST",
        "body": "What is the one AI workflow you want to simplify this week?",
        "source_refs": ["original-editorial"],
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
