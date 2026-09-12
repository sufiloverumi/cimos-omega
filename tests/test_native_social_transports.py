import pytest

from cimos_control.native_social_transports import (
    build_facebook_reel_start,
    build_facebook_reel_finish,
    build_tiktok_creator_info_request,
    build_tiktok_direct_post_request,
    validate_https_media_url,
)


def test_https_media_url_required():
    with pytest.raises(ValueError, match="HTTPS"):
        validate_https_media_url("http://example.com/video.mp4")


def test_facebook_start_uses_page_id_and_access_token_without_leaking_token():
    req = build_facebook_reel_start(page_id="12345", access_token="secret-token")
    assert req["method"] == "POST"
    assert "/12345/video_reels" in req["url"]
    assert req["params"]["upload_phase"] == "start"
    assert req["params"]["access_token"] == "secret-token"
    assert "secret-token" not in req["url"]


def test_facebook_finish_publishes_exact_video():
    req = build_facebook_reel_finish(page_id="12345", access_token="secret-token", video_id="v1", description="hello")
    assert req["params"]["upload_phase"] == "finish"
    assert req["params"]["video_state"] == "PUBLISHED"
    assert req["params"]["video_id"] == "v1"
    assert req["params"]["description"] == "hello"


def test_tiktok_creator_info_uses_official_endpoint_and_bearer_auth():
    req = build_tiktok_creator_info_request(access_token="tt-token")
    assert req["url"].endswith("/v2/post/publish/creator_info/query/")
    assert req["headers"]["Authorization"] == "Bearer tt-token"


def test_tiktok_direct_post_pull_from_verified_url():
    req = build_tiktok_direct_post_request(
        access_token="tt-token",
        media_url="https://media.example.com/video.mp4",
        title="test",
        privacy_level="PUBLIC_TO_EVERYONE",
    )
    assert req["url"].endswith("/v2/post/publish/video/init/")
    body = req["json"]
    assert body["source_info"]["source"] == "PULL_FROM_URL"
    assert body["source_info"]["video_url"] == "https://media.example.com/video.mp4"
    assert body["post_info"]["privacy_level"] == "PUBLIC_TO_EVERYONE"
