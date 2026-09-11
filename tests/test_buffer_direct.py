import pytest
from cimos_control.buffer_direct import build_create_post_query, verify_create_post_response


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
