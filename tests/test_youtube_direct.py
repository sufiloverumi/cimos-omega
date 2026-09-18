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
    ensure_public_privacy,
    exchange_authorization_code,
)


def test_content_marker_is_stable():
    assert content_marker("CIMOS-FACTS-3224125707") == "CIMOS_CONTENT_ID=CIMOS-FACTS-3224125707"


def test_multipart_upload_contains_metadata_marker_and_video_bytes():
    body, content_type = build_multipart_upload(title="Test title", description="Evidence first.", content_id="CIMOS-FACTS-3224125707", video_bytes=b"\x00\x01video", privacy_status="private")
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
    replies = iter([{}, {}, {"id":"v1","snippet":{"channelId":"UC_EXPECTED"},"status":{"privacyStatus":"private","uploadStatus":"uploaded"},"processingDetails":{"processingStatus":"processing"}}, {"id":"v1","snippet":{"channelId":"UC_EXPECTED"},"status":{"privacyStatus":"private","uploadStatus":"processed"},"processingDetails":{"processingStatus":"succeeded"}}])
    sleeps=[]
    result=await_processed_readback(lambda: next(replies), expected_channel_id="UC_EXPECTED", attempts=4, delay_seconds=1, sleeper=sleeps.append)
    assert result["id"]=="v1"
    assert len(sleeps)==3


def test_await_processed_readback_fails_if_provider_never_exposes_video():
    with pytest.raises(RuntimeError, match="did not reach succeeded"):
        await_processed_readback(lambda: {}, expected_channel_id="UC_EXPECTED", attempts=3, delay_seconds=0, sleeper=lambda _: None)


def test_await_processed_readback_rejects_wrong_channel():
    with pytest.raises(RuntimeError, match="channel mismatch"):
        await_processed_readback(lambda: {"id":"v1","snippet":{"channelId":"UC_WRONG"},"status":{"uploadStatus":"uploaded"},"processingDetails":{"processingStatus":"succeeded"}}, expected_channel_id="UC_EXPECTED", attempts=1)


def test_authorization_url_requests_offline_upload_read_and_analytics_access():
    url=authorization_url("client-123","http://localhost:8765/callback",state="DAAS-FACTS")
    assert "access_type=offline" in url
    assert "youtube.upload" in url
    assert "youtube.readonly" in url
    assert "yt-analytics.readonly" in url


def test_authorization_code_exchange_requires_offline_refresh_token():
    requests=[]
    def opener(request):
        requests.append(request)
        class Response:
            def __enter__(self): return self
            def __exit__(self,*args): pass
            def read(self): return b'{"access_token":"access","refresh_token":"refresh"}'
        return Response()
    result=exchange_authorization_code(client_id="client",client_secret="secret",code="code",redirect_uri="http://localhost:8765/callback",opener=opener)
    assert result["refresh_token"]=="refresh"
    assert b"grant_type=authorization_code" in requests[0].data
    assert b"redirect_uri=http%3A%2F%2Flocalhost%3A8765%2Fcallback" in requests[0].data


def test_certified_metadata_rejects_non_final_av_payload():
    with pytest.raises(RuntimeError, match="FINAL_AV_QA_PASS"):
        certified_metadata({"title":"x","description":"y","final_av_qa_status":"FAIL"})


def test_certified_metadata_returns_approved_title_and_description():
    title,description=certified_metadata({"title":"One Simple Change Makes the System Clearer","description":"Original evergreen short.","final_av_qa_status":"FINAL_AV_QA_PASS","vnext_certification_candidate":True,"tts_engine":"kokoro","voice_naturalness_status":"PASS","visual_relevance_status":"PASS","scene_variety_status":"PASS","caption_status":"PASS","audio_mix_status":"PASS"})
    assert title=="One Simple Change Makes the System Clearer"
    assert description=="Original evergreen short."


def test_ensure_public_privacy_updates_private_existing_video_and_verifies_readback():
    calls=[]
    def opener(request):
        calls.append((request.full_url, request.get_method(), request.data))
        class R:
            def __enter__(self): return self
            def __exit__(self,*a): pass
            def read(self):
                if request.get_method()=="PUT":
                    return b'{"id":"v1","status":{"privacyStatus":"public"}}'
                get_count=sum(1 for _,method,_ in calls if method=="GET")
                privacy="private" if get_count == 1 else "public"
                return json.dumps({"items":[{"id":"v1","snippet":{"channelId":"UC_EXPECTED"},"status":{"privacyStatus":privacy,"uploadStatus":"processed"},"processingDetails":{"processingStatus":"succeeded"}}]}).encode("utf-8")
        return R()
    result=ensure_public_privacy("token","v1",expected_channel_id="UC_EXPECTED",opener=opener)
    assert result["status"]["privacyStatus"]=="public"
    assert any(method=="PUT" and b'"privacyStatus": "public"' in data for _,method,data in calls)
