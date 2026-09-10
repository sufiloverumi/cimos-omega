import json

import pytest

from cimos_control.youtube_direct import (
    authorization_url,
    await_processed_readback,
    build_multipart_upload,
    certified_metadata,
    content_marker,
    ensure_authorized_channel,
    find_existing_content,
    find_existing_content_across_pages,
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


def test_find_existing_content_across_pages_scans_all_upload_pages():
    marker = content_marker("CIMOS-FACTS-3224125707")
    pages = {
        None: {"items": [], "nextPageToken": "page-2"},
        "page-2": {
            "items": [
                {
                    "snippet": {
                        "description": f"Evidence\n\n{marker}",
                        "resourceId": {"videoId": "yt-provider-page-2"},
                    }
                }
            ]
        },
    }
    visited = []

    def fetch_page(page_token):
        visited.append(page_token)
        return pages[page_token]

    assert (
        find_existing_content_across_pages(fetch_page, "CIMOS-FACTS-3224125707")
        == "yt-provider-page-2"
    )
    assert visited == [None, "page-2"]


def test_find_existing_content_across_pages_rejects_pagination_loop():
    def fetch_page(page_token):
        return {"items": [], "nextPageToken": "same-token"}

    with pytest.raises(RuntimeError, match="pagination loop"):
        find_existing_content_across_pages(fetch_page, "CIMOS-FACTS-3224125707")


def readback(processing_status="succeeded", channel_id="UC_EXPECTED"):
    return {
        "id": "yt-provider-123",
        "snippet": {"channelId": channel_id},
        "status": {"privacyStatus": "private", "uploadStatus": "uploaded"},
        "processingDetails": {"processingStatus": processing_status},
    }


def test_await_processed_readback_waits_until_youtube_processing_succeeds():
    responses = iter([readback("processing"), readback("succeeded")])
    sleeps = []

    result = await_processed_readback(
        lambda: next(responses),
        expected_channel_id="UC_EXPECTED",
        attempts=3,
        delay_seconds=0,
        sleeper=lambda seconds: sleeps.append(seconds),
    )

    assert result["id"] == "yt-provider-123"
    assert result["processingDetails"]["processingStatus"] == "succeeded"
    assert sleeps == [0]


def test_await_processed_readback_fails_closed_on_wrong_channel():
    with pytest.raises(RuntimeError, match="provider readback channel mismatch"):
        await_processed_readback(
            lambda: readback("succeeded", channel_id="UC_WRONG"),
            expected_channel_id="UC_EXPECTED",
            attempts=1,
            delay_seconds=0,
            sleeper=lambda seconds: None,
        )


def test_await_processed_readback_fails_closed_on_processing_failure():
    with pytest.raises(RuntimeError, match="YouTube processing failed"):
        await_processed_readback(
            lambda: readback("failed"),
            expected_channel_id="UC_EXPECTED",
            attempts=1,
            delay_seconds=0,
            sleeper=lambda seconds: None,
        )


def test_authorization_url_requests_offline_upload_and_read_access():
    url = authorization_url("client-123", "http://localhost:8765/callback", state="DAAS-FACTS")
    assert "access_type=offline" in url
    assert "prompt=consent" in url
    assert "youtube.upload" in url
    assert "youtube.readonly" in url
    assert "state=DAAS-FACTS" in url


def test_certified_metadata_rejects_non_final_av_payload():
    with pytest.raises(RuntimeError, match="FINAL_AV_QA_PASS"):
        certified_metadata({"title": "x", "description": "y", "final_av_qa_status": "FAIL"})


def test_certified_metadata_returns_approved_title_and_description():
    title, description = certified_metadata(
        {
            "title": "One Simple Change Makes the System Clearer",
            "description": "Original evergreen short.",
            "final_av_qa_status": "FINAL_AV_QA_PASS",
            "vnext_certification_candidate": True,
            "tts_engine": "kokoro",
            "voice_naturalness_status": "PASS",
            "visual_relevance_status": "PASS",
            "scene_variety_status": "PASS",
            "caption_status": "PASS",
            "audio_mix_status": "PASS",
        }
    )
    assert title == "One Simple Change Makes the System Clearer"
    assert description == "Original evergreen short."
