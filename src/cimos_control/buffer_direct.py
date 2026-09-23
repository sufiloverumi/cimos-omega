from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Mapping


BUFFER_API_URL = "https://api.buffer.com"
SUPPORTED_CHANNELS = {
    "ROYAL7_FACEBOOK": {"platform": "facebook", "channel_id": "6a8c952cccaf649a670b374f"},
    "MILLIONLUXURY9_TIKTOK": {"platform": "tiktok", "channel_id": "6a8c76c5ccaf649a6709c11d"},
}


@dataclass(frozen=True)
class BufferPostEvidence:
    channel_key: str
    channel_id: str
    post_id: str
    status: str
    external_link: str | None


@dataclass(frozen=True)
class BufferRateLimitInfo:
    window: str | None
    retry_after_seconds: int | None
    remaining: int | None
    raw_rate_limit: str | None


def _safe_graphql(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


def parse_rate_limit_error(body: str, headers: Mapping[str, str]) -> BufferRateLimitInfo:
    window = None
    try:
        payload = json.loads(body or "{}")
        errors = payload.get("errors") or []
        if errors:
            window = ((errors[0].get("extensions") or {}).get("window"))
    except (ValueError, TypeError, AttributeError):
        pass

    retry_raw = headers.get("Retry-After") or headers.get("retry-after")
    retry_after = int(retry_raw) if str(retry_raw or "").isdigit() else None
    raw_rate_limit = headers.get("RateLimit") or headers.get("ratelimit")
    remaining = None
    if raw_rate_limit:
        match = re.search(r"(?:^|;)\s*r=(\d+)", raw_rate_limit)
        if match:
            remaining = int(match.group(1))
    return BufferRateLimitInfo(
        window=window,
        retry_after_seconds=retry_after,
        remaining=remaining,
        raw_rate_limit=raw_rate_limit,
    )


def should_retry_rate_limit(window: str | None, retry_after_seconds: int | None, *, max_wait_seconds: int = 900) -> bool:
    if window != "15m" or retry_after_seconds is None:
        return False
    return 0 < retry_after_seconds <= max_wait_seconds


def build_create_post_query(channel_key: str, text: str, media_url: str) -> str:
    if channel_key not in SUPPORTED_CHANNELS:
        raise ValueError(f"unsupported Buffer channel: {channel_key}")
    if not media_url.startswith("https://"):
        raise ValueError("media_url must be HTTPS")
    channel = SUPPORTED_CHANNELS[channel_key]
    safe_text = _safe_graphql(text)
    safe_url = _safe_graphql(media_url)
    if channel["platform"] == "facebook":
        metadata = "metadata: { facebook: { type: reel } }"
    else:
        metadata = "metadata: { tiktok: { isAiGenerated: true } }"
    return (
        "mutation CreateVideoPost { createPost(input: { "
        f'text: "{safe_text}" channelId: "{channel["channel_id"]}" '
        "schedulingType: automatic mode: shareNow aiAssisted: true "
        f"{metadata} assets: [{{ video: {{ url: \"{safe_url}\" }} }}] "
        "}) { ... on PostActionSuccess { post { id text dueAt status externalLink channelId } } "
        "... on MutationError { message } } }"
    )


def build_youtube_create_post_query(
    channel_key: str, channel_id: str, text: str, media_url: str
) -> str:
    """Build a fail-closed queued YouTube upload for an exact discovered Buffer channel."""
    if channel_key not in {"DAAS-FACTS", "DAAS-BUSINESS", "MONEY-SYSTEMS"}:
        raise ValueError(f"unsupported Buffer YouTube channel: {channel_key}")
    if not channel_id.strip():
        raise ValueError("channel_id is required")
    if not media_url.startswith("https://"):
        raise ValueError("media_url must be HTTPS")
    safe_text = _safe_graphql(text)
    safe_url = _safe_graphql(media_url)
    safe_title = _safe_graphql(text.strip().splitlines()[0][:100] or channel_key)
    return (
        "mutation CreateYouTubeVideoPost { createPost(input: { "
        f'text: "{safe_text}" channelId: "{_safe_graphql(channel_id)}" '
        "schedulingType: automatic mode: addToQueue aiAssisted: true "
        f'metadata: {{ youtube: {{ title: "{safe_title}" categoryId: "27" privacy: public '
        "isAiGenerated: true madeForKids: false embeddable: true } } "
        f"assets: [{{ video: {{ url: \"{safe_url}\" }} }}] "
        "}) { ... on PostActionSuccess { post { id text dueAt status externalLink channelId } } "
        "... on MutationError { message } } }"
    )


def verify_create_post_response(channel_key: str, payload: dict[str, Any]) -> BufferPostEvidence:
    channel = SUPPORTED_CHANNELS[channel_key]
    return verify_buffer_post_response(channel_key, channel["channel_id"], payload)


def verify_buffer_post_response(
    channel_key: str, expected_channel_id: str, payload: dict[str, Any]
) -> BufferPostEvidence:
    create_post = ((payload.get("data") or {}).get("createPost") or {})
    if create_post.get("message") and not create_post.get("post"):
        raise ValueError(f"Buffer mutation failed: {create_post['message']}")
    post = create_post.get("post") or {}
    if not post.get("id"):
        raise ValueError("Buffer response missing post id")
    if post.get("channelId") != expected_channel_id:
        raise ValueError("Buffer channel mismatch")
    status = str(post.get("status") or "")
    if not status:
        raise ValueError("Buffer response missing status")
    return BufferPostEvidence(
        channel_key=channel_key,
        channel_id=post["channelId"],
        post_id=str(post["id"]),
        status=status,
        external_link=post.get("externalLink"),
    )
