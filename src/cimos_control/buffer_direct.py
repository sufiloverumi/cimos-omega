from __future__ import annotations

from dataclasses import dataclass
from typing import Any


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


def build_create_post_query(channel_key: str, text: str, media_url: str) -> str:
    if channel_key not in SUPPORTED_CHANNELS:
        raise ValueError(f"unsupported Buffer channel: {channel_key}")
    if not media_url.startswith("https://"):
        raise ValueError("media_url must be HTTPS")
    channel = SUPPORTED_CHANNELS[channel_key]
    safe_text = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
    safe_url = media_url.replace("\\", "\\\\").replace('"', '\\"')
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


def verify_create_post_response(channel_key: str, payload: dict[str, Any]) -> BufferPostEvidence:
    channel = SUPPORTED_CHANNELS[channel_key]
    create_post = ((payload.get("data") or {}).get("createPost") or {})
    if create_post.get("message") and not create_post.get("post"):
        raise ValueError(f"Buffer mutation failed: {create_post['message']}")
    post = create_post.get("post") or {}
    if not post.get("id"):
        raise ValueError("Buffer response missing post id")
    if post.get("channelId") != channel["channel_id"]:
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
