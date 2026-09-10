import pytest

from cimos_control.youtube_direct import (
    authorization_url,
    await_processed_readback,
    build_multipart_upload,
    certified_metadata,
    content_marker,
    ensure_authorized_channel,
    find_existing_content,
)


def test_content_marker_is_stable():
    assert content_marker("CIMOS-FACTS-3224125707") == "CIMOS_CONTENT_ID=CIMOS-FACTS-3224125707"


def test_multipart_upload_contains_metadata_marker_and_video_bytes():
    body, content_type = build_multipart_upload(
        title="Test title", description="Evidence first.", content_id="CIMOS-FACTS-3224125707",
        video_bytes=b"\x00\x01video", privacy_status="private")
    assert content_type.startswith("multipart/related; boundary=")
    assert b'CIMOS_CONTENT_ID=CIMOS-FACTS-3224125707' in body
    assert b'"privacyStatus": "private"' in body


def test_ensure_authorized_channel_rejects_wrong_channel():
    with pytest.raises(RuntimeError, match="authorized YouTube channel mismatch"):
        ensure_authorized_channel({"items": [{"id": "UC_WRONG"}]}, expected_channel_id="UC_EXPECTED")


def test_find_existing_content_returns_provider_video_id_from_uploads_playlist():
    marker = content_marker("CIMOS-FACTS-3224125707")
    response = {"items": [{"snippet": {"description": f"Some copy\n\n{marker}", "resourceId": {"videoId": "yt-provider-123"}}}]}
    assert find_existing_content(response, "CIMOS-FACTS-3224125707") == "yt-provider-123"


def test_find_existing_content_returns_none_when_marker_absent():
    assert find_existing_content({"items": []}, "CIMOS-FACTS-3224125707") is None


def test_await_processed_readback_tolerates_transient_provider_visibility():
    replies = iter([
        {},
        {},
        {"id":"v1","snippet":{"channelId":"UC_EXPECTED"},"status":{"privacyStatus":"private","uploadStatus":"uploaded"},"processingDetails":{"processingStatus":"processing"}},
        {"id":"v1","snippet":{"channelId":"UC_EXPECTED"},"status":{"privacyStatus":"private","uploadStatus":"processed"},"processingDetails":{"processingStatus":"succeeded"}},
    ])
    sleeps=[]
    result = await_processed_readback(lambda: next(replies), expected_channel_id="UC_EXPECTED", attempts=4, delay_seconds=1, sleeper=sleeps.append)
    assert result["id"] == "v1"
    assert len(sleeps) == 3


def test_await_processed_readback_fails_if_provider_never_exposes_video():
    with pytest.raises(RuntimeError, match="did not reach succeeded"):
        await_processed_readback(lambda: {}, expected_channel_id="UC_EXPECTED", attempts=3, delay_seconds=0, sleeper=lambda _: None)


def test_await_processed_readback_rejects_wrong_channel():
    with pytest.raises(RuntimeError, match="channel mismatch"):
        await_processed_readback(lambda: {"id":"v1","snippet":{"channelId":"UC_WRONG"},"status":{"uploadStatus":"uploaded"},"processingDetails":{"processingStatus":"succeeded"}}, expected_channel_id="UC_EXPECTED", attempts=1)


def test_authorization_url_requests_offline_upload_and_read_access():
    url = authorization_url("client-123", "http://localhost:8765/callback", state="DAAS-FACTS")
    assert "access_type=offline" in url and "youtube.upload" in url and "youtube.readonly" in url


def test_certified_metadata_rejects_non_final_av_payload():
    with pytest.raises(RuntimeError, match="FINAL_AV_QA_PASS"):
        certified_metadata({"title": "x", "description": "y", "final_av_qa_status": "FAIL"})


def test_certified_metadata_returns_approved_title_and_description():
    title, description = certified_metadata({
        "title":"One Simple Change Makes the System Clearer","description":"Original evergreen short.",
        "final_av_qa_status":"FINAL_AV_QA_PASS","vnext_certification_candidate":True,"tts_engine":"kokoro",
        "voice_naturalness_status":"PASS","visual_relevance_status":"PASS","scene_variety_status":"PASS",
        "caption_status":"PASS","audio_mix_status":"PASS"})
    assert title == "One Simple Change Makes the System Clearer"
    assert description == "Original evergreen short."
