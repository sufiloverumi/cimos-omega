import pytest
from cimos_control.buffer_direct import (
    build_create_post_query,
    verify_create_post_response,
    parse_rate_limit_error,
    should_retry_rate_limit,
)


def test_facebook_route_uses_exact_royal7_channel():
    q = build_create_post_query("ROYAL7_FACEBOOK", "hello", "https://example.com/video.mp4")
    assert 'channelId: "6a8c952cccaf649a670b374f"' in q
    assert "facebook: { type: reel }" in q


def test_tiktok_route_uses_exact_millionluxury9_channel():
    q = build_create_post_query("MILLIONLUXURY9_TIKTOK", "hello", "https://example.com/video.mp4")
    assert 'channelId: "6a8c76c5ccaf649a6709c11d"' in q
    assert "tiktok: { isAiGenerated: true }" in q


def test_wrong_channel_readback_fails_closed():
    with pytest.raises(ValueError, match="channel mismatch"):
        verify_create_post_response("ROYAL7_FACEBOOK", {"data":{"createPost":{"post":{"id":"p1","status":"sent","channelId":"wrong"}}}})


def test_valid_provider_response_is_recorded():
    evidence = verify_create_post_response("MILLIONLUXURY9_TIKTOK", {"data":{"createPost":{"post":{"id":"p2","status":"sent","externalLink":"https://example.com/post","channelId":"6a8c76c5ccaf649a6709c11d"}}}})
    assert evidence.post_id == "p2"
    assert evidence.external_link == "https://example.com/post"


def test_rate_limit_error_parses_window_and_retry_after():
    body = '{"errors":[{"message":"Too many requests from this client. Please try again later.","extensions":{"code":"RATE_LIMIT_EXCEEDED","window":"15m"}}]}'
    info = parse_rate_limit_error(body, {"Retry-After": "753", "RateLimit": '"100-in-15min";r=0;t=753'})
    assert info.window == "15m"
    assert info.retry_after_seconds == 753
    assert info.remaining == 0


def test_governor_retries_only_short_windows_within_cap():
    assert should_retry_rate_limit("15m", 120, max_wait_seconds=900) is True
    assert should_retry_rate_limit("24h", 3600, max_wait_seconds=900) is False
    assert should_retry_rate_limit("30d", 86400, max_wait_seconds=900) is False
    assert should_retry_rate_limit("15m", 901, max_wait_seconds=900) is False


def test_youtube_route_uses_discovered_exact_channel_id():
    from cimos_control.buffer_direct import build_youtube_create_post_query

    query = build_youtube_create_post_query(
        "DAAS-FACTS",
        "buffer-channel-daas-facts",
        "A verified fact. #shorts",
        "https://media.example/cimos/facts/video.mp4",
    )

    assert 'channelId: "buffer-channel-daas-facts"' in query
    assert "youtube:" in query
    assert "shareNow" not in query
