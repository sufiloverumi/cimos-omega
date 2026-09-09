import json

import pytest

from cimos_control.youtube_direct import (
    build_multipart_upload,
    content_marker,
    ensure_authorized_channel,
    find_existing_content,
)


def test_content_marker_is_stable():
    assert content_marker("CIMOS-FACTS-3224125707") == "CIMOS_CONTENT_ID=CIMOS-FACTS-3224125707"


def test_multipart_upload_contains_metadata_marker_and_video_bytes():
    body, content_type = build_multipart_upload(
        title="Test title",
        description="Evidence first.",
        content_id="CIMOS-FACTS-3224125707",
        video_bytes=b"\x00\x01video",
        privacy_status="private",
    )
    assert content_type.startswith("multipart/related; boundary=")
    assert b'"title": "Test title"' in body
    assert b'CIMOS_CONTENT_ID=CIMOS-FACTS-3224125707' in body
    assert b'"privacyStatus": "private"' in body
    assert b"\x00\x01video" in body


def test_ensure_authorized_channel_rejects_wrong_channel():
    with pytest.raises(RuntimeError, match="authorized YouTube channel mismatch"):
        ensure_authorized_channel(
            {"items": [{"id": "UC_WRONG"}]},
            expected_channel_id="UC_EXPECTED",
        )


def test_find_existing_content_returns_provider_video_id_from_uploads_playlist():
    marker = content_marker("CIMOS-FACTS-3224125707")
    response = {
        "items": [
            {
                "snippet": {
                    "description": f"Some copy\n\n{marker}",
                    "resourceId": {"videoId": "yt-provider-123"},
                }
            }
        ]
    }
    assert find_existing_content(response, "CIMOS-FACTS-3224125707") == "yt-provider-123"


def test_find_existing_content_returns_none_when_marker_absent():
    assert find_existing_content({"items": []}, "CIMOS-FACTS-3224125707") is None
