from __future__ import annotations

from typing import Any


META_GRAPH_VERSION = "v24.0"
META_GRAPH_BASE = f"https://graph.facebook.com/{META_GRAPH_VERSION}"
TIKTOK_API_BASE = "https://open.tiktokapis.com"


def validate_https_media_url(media_url: str) -> str:
    if not isinstance(media_url, str) or not media_url.startswith("https://"):
        raise ValueError("media_url must use HTTPS")
    return media_url


def build_facebook_reel_start(*, page_id: str, access_token: str) -> dict[str, Any]:
    if not page_id or not access_token:
        raise ValueError("page_id and access_token are required")
    return {
        "method": "POST",
        "url": f"{META_GRAPH_BASE}/{page_id}/video_reels",
        "params": {
            "upload_phase": "start",
            "access_token": access_token,
        },
    }


def build_facebook_reel_finish(
    *, page_id: str, access_token: str, video_id: str, description: str
) -> dict[str, Any]:
    if not all((page_id, access_token, video_id)):
        raise ValueError("page_id, access_token and video_id are required")
    return {
        "method": "POST",
        "url": f"{META_GRAPH_BASE}/{page_id}/video_reels",
        "params": {
            "upload_phase": "finish",
            "video_state": "PUBLISHED",
            "video_id": video_id,
            "description": description,
            "access_token": access_token,
        },
    }


def build_tiktok_creator_info_request(*, access_token: str) -> dict[str, Any]:
    if not access_token:
        raise ValueError("access_token is required")
    return {
        "method": "POST",
        "url": f"{TIKTOK_API_BASE}/v2/post/publish/creator_info/query/",
        "headers": {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
        },
        "json": {},
    }


def build_tiktok_direct_post_request(
    *,
    access_token: str,
    media_url: str,
    title: str,
    privacy_level: str,
    disable_duet: bool = False,
    disable_comment: bool = False,
    disable_stitch: bool = False,
) -> dict[str, Any]:
    validate_https_media_url(media_url)
    if not access_token:
        raise ValueError("access_token is required")
    allowed = {
        "PUBLIC_TO_EVERYONE",
        "MUTUAL_FOLLOW_FRIENDS",
        "FOLLOWER_OF_CREATOR",
        "SELF_ONLY",
    }
    if privacy_level not in allowed:
        raise ValueError("privacy_level is invalid")
    return {
        "method": "POST",
        "url": f"{TIKTOK_API_BASE}/v2/post/publish/video/init/",
        "headers": {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
        },
        "json": {
            "post_info": {
                "title": title,
                "privacy_level": privacy_level,
                "disable_duet": disable_duet,
                "disable_comment": disable_comment,
                "disable_stitch": disable_stitch,
            },
            "source_info": {
                "source": "PULL_FROM_URL",
                "video_url": media_url,
            },
        },
    }
