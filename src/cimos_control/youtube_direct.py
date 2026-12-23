from __future__ import annotations

import json
from datetime import datetime
import time
import urllib.parse
import urllib.request
import uuid
from typing import Any, Callable

from .quality_recovery import evaluate_production_quality

YOUTUBE_API = "https://www.googleapis.com/youtube/v3"
YOUTUBE_UPLOAD_API = "https://www.googleapis.com/upload/youtube/v3/videos"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
YOUTUBE_SCOPES = (
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
)


def content_marker(content_id: str) -> str:
    return f"CIMOS_CONTENT_ID={content_id}"


def authorization_url(client_id: str, redirect_uri: str, *, state: str) -> str:
    params = urllib.parse.urlencode({"client_id": client_id,"redirect_uri": redirect_uri,"response_type": "code","scope": " ".join(YOUTUBE_SCOPES),"access_type": "offline","prompt": "consent","include_granted_scopes": "true","state": state})
    return f"{GOOGLE_AUTH_URL}?{params}"


def certified_metadata(payload: dict[str, Any]) -> tuple[str, str]:
    if payload.get("final_av_qa_status") != "FINAL_AV_QA_PASS":
        raise RuntimeError("metadata is not FINAL_AV_QA_PASS")
    if payload.get("vnext_certification_candidate") is not True and payload.get("vnext_certified") is not True:
        raise RuntimeError("metadata is not VNext certified")
    quality = evaluate_production_quality(payload)
    if not quality["publish_ready"]:
        raise RuntimeError("production quality HOLD: " + ",".join(quality["hold_reasons"]))
    title = str(payload.get("title", "")).strip()
    description = str(payload.get("description", "")).strip()
    if not title or not description:
        raise RuntimeError("certified metadata is missing title or description")
    return title, description


def _json_request(url: str, *, method: str = "GET", access_token: str | None = None, data: bytes | None = None, content_type: str | None = None, opener: Callable[..., Any] = urllib.request.urlopen) -> dict[str, Any]:
    headers = {"Accept": "application/json"}
    if access_token: headers["Authorization"] = f"Bearer {access_token}"
    if content_type: headers["Content-Type"] = content_type
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    with opener(request) as response:
        payload = response.read()
    return json.loads(payload.decode("utf-8")) if payload else {}


def refresh_access_token(*, client_id: str, client_secret: str, refresh_token: str, opener: Callable[..., Any] = urllib.request.urlopen) -> str:
    encoded = urllib.parse.urlencode({"client_id": client_id,"client_secret": client_secret,"refresh_token": refresh_token,"grant_type": "refresh_token"}).encode("utf-8")
    payload = _json_request(GOOGLE_TOKEN_URL, method="POST", data=encoded, content_type="application/x-www-form-urlencoded", opener=opener)
    token = payload.get("access_token")
    if not token:
        raise RuntimeError("Google OAuth refresh failed")
    return str(token)


def exchange_authorization_code(*, client_id: str, client_secret: str, code: str, redirect_uri: str, opener: Callable[..., Any] = urllib.request.urlopen) -> dict[str, Any]:
    encoded = urllib.parse.urlencode({
        "client_id": client_id,
        "client_secret": client_secret,
        "code": code,
        "redirect_uri": redirect_uri,
        "grant_type": "authorization_code",
    }).encode("utf-8")
    payload = _json_request(GOOGLE_TOKEN_URL, method="POST", data=encoded, content_type="application/x-www-form-urlencoded", opener=opener)
    if not payload.get("access_token") or not payload.get("refresh_token"):
        raise RuntimeError("Google OAuth exchange did not return an offline refresh token")
    return payload


def ensure_authorized_channel(response: dict[str, Any], expected_channel_id: str) -> dict[str, Any]:
    items = response.get("items") or []
    if len(items) != 1:
        raise RuntimeError("unable to resolve exactly one authorized YouTube channel")
    channel = items[0]
    actual = str(channel.get("id", ""))
    if actual != expected_channel_id:
        raise RuntimeError(f"authorized YouTube channel mismatch: expected {expected_channel_id}, got {actual or '<none>'}")
    return channel


def _matches(description: str, content_id: str) -> bool:
    markers = [line.strip() for line in description.splitlines() if line.strip().startswith("CIMOS_CONTENT_ID=")]
    if content_marker(content_id) in markers and len(markers) != 1:
        raise RuntimeError("ambiguous provider markers")
    return markers == [content_marker(content_id)]


def find_existing_content(response: dict[str, Any], content_id: str) -> str | None:
    for item in response.get("items") or []:
        snippet = item.get("snippet") or {}
        if _matches(str(snippet.get("description", "")), content_id):
            video_id = (snippet.get("resourceId") or {}).get("videoId")
            if video_id:
                return str(video_id)
    return None


def find_existing_content_across_pages(fetch_page: Callable[[str | None], dict[str, Any]], content_id: str) -> str | None:
    page_token: str | None = None
    seen_tokens: set[str] = set()
    while True:
        response = fetch_page(page_token)
        existing = find_existing_content(response, content_id)
        if existing:
            return existing
        next_token = str(response.get("nextPageToken", "")).strip()
        if not next_token:
            return None
        if next_token in seen_tokens:
            raise RuntimeError("YouTube uploads playlist pagination loop detected")
        seen_tokens.add(next_token)
        page_token = next_token


def await_processed_readback(fetch_readback: Callable[[], dict[str, Any]], *, expected_channel_id: str, attempts: int = 20, delay_seconds: float = 15.0, sleeper: Callable[[float], None] = time.sleep) -> dict[str, Any]:
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    last_processing = "<not-visible>"
    last_upload = "<not-visible>"
    for attempt in range(attempts):
        readback = fetch_readback()
        if not readback:
            if attempt + 1 < attempts:
                sleeper(delay_seconds)
                continue
            break
        actual_channel = str((readback.get("snippet") or {}).get("channelId", "")).strip()
        if actual_channel != expected_channel_id:
            raise RuntimeError(f"provider readback channel mismatch: expected {expected_channel_id}, got {actual_channel or '<none>'}")
        status = readback.get("status") or {}
        last_upload = str(status.get("uploadStatus", "")).strip() or "<none>"
        last_processing = str((readback.get("processingDetails") or {}).get("processingStatus", "")).strip() or "<none>"
        if last_processing == "succeeded":
            return readback
        if last_processing in {"failed", "terminated"} or last_upload in {"failed", "rejected", "deleted"}:
            raise RuntimeError(f"YouTube processing failed: processingStatus={last_processing}, uploadStatus={last_upload}")
        if attempt + 1 < attempts:
            sleeper(delay_seconds)
    raise RuntimeError(f"YouTube processing did not reach succeeded state within bounded verification: processingStatus={last_processing}, uploadStatus={last_upload}")


def build_multipart_upload(*, title: str, description: str, content_id: str, video_bytes: bytes, privacy_status: str, publish_at: str | None = None) -> tuple[bytes, str]:
    if privacy_status not in {"private", "unlisted", "public"}:
        raise ValueError("privacy_status must be private, unlisted, or public")
    marker = content_marker(content_id)
    if not _matches(description, content_id):
        if "CIMOS_CONTENT_ID=" in description:
            raise ValueError("unexpected existing content marker")
        description = f"{description.rstrip()}\n\n{marker}".strip()
    status: dict[str, Any] = {"privacyStatus": privacy_status}
    if publish_at:
        status = {"privacyStatus": "private", "publishAt": publish_at}
    metadata = {"snippet": {"title": title, "description": description, "categoryId": "22"}, "status": status}
    boundary = f"cimos-{uuid.uuid4().hex}"
    body = b"".join([f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n".encode(),json.dumps(metadata).encode("utf-8"),f"\r\n--{boundary}\r\nContent-Type: video/mp4\r\n\r\n".encode(),video_bytes,f"\r\n--{boundary}--\r\n".encode()])
    return body, f"multipart/related; boundary={boundary}"


def _authorized_channel(access_token: str, opener=urllib.request.urlopen) -> dict[str, Any]:
    params = urllib.parse.urlencode({"part": "id,contentDetails,snippet", "mine": "true"})
    return _json_request(f"{YOUTUBE_API}/channels?{params}", access_token=access_token, opener=opener)


def _playlist_items(access_token: str, playlist_id: str, *, page_token: str | None = None, opener=urllib.request.urlopen) -> dict[str, Any]:
    query: dict[str, Any] = {"part": "snippet", "playlistId": playlist_id, "maxResults": "50"}
    if page_token:
        query["pageToken"] = page_token
    return _json_request(f"{YOUTUBE_API}/playlistItems?{urllib.parse.urlencode(query)}", access_token=access_token, opener=opener)


def _video_readback(access_token: str, video_id: str, opener=urllib.request.urlopen) -> dict[str, Any]:
    params = urllib.parse.urlencode({"part": "id,snippet,status,processingDetails", "id": video_id})
    response = _json_request(f"{YOUTUBE_API}/videos?{params}", access_token=access_token, opener=opener)
    items = response.get("items") or []
    if not items:
        return {}
    if len(items) != 1:
        raise RuntimeError(f"YouTube provider returned multiple readbacks for {video_id}")
    return items[0]


def _download(url: str, opener=urllib.request.urlopen) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "CIMOS/1.0"})
    with opener(request) as response:
        return response.read()


def load_certified_metadata(url: str, opener=urllib.request.urlopen) -> tuple[str, str]:
    raw = _download(url, opener=opener)
    if not raw:
        raise RuntimeError("R2 metadata download returned empty content")
    return certified_metadata(json.loads(raw.decode("utf-8")))


def _upload(*, access_token: str, title: str, description: str, content_id: str, video_bytes: bytes, privacy_status: str, publish_at: str | None, opener=urllib.request.urlopen) -> dict[str, Any]:
    body, content_type = build_multipart_upload(title=title, description=description, content_id=content_id, video_bytes=video_bytes, privacy_status=privacy_status, publish_at=publish_at)
    params = urllib.parse.urlencode({"uploadType": "multipart", "part": "snippet,status"})
    return _json_request(f"{YOUTUBE_UPLOAD_API}?{params}", method="POST", access_token=access_token, data=body, content_type=content_type, opener=opener)



def ensure_public_privacy(access_token: str, video_id: str, *, expected_channel_id: str, opener=urllib.request.urlopen) -> dict[str, Any]:
    current = _video_readback(access_token, video_id, opener=opener)
    if not current:
        raise RuntimeError(f"YouTube provider did not expose existing video {video_id}")
    actual_channel = str((current.get("snippet") or {}).get("channelId", "")).strip()
    if actual_channel != expected_channel_id:
        raise RuntimeError(f"provider readback channel mismatch: expected {expected_channel_id}, got {actual_channel or '<none>'}")
    if str((current.get("status") or {}).get("privacyStatus", "")).strip() != "public":
        body = json.dumps({"id": video_id, "status": {"privacyStatus": "public"}}).encode("utf-8")
        params = urllib.parse.urlencode({"part": "status"})
        _json_request(f"{YOUTUBE_API}/videos?{params}", method="PUT", access_token=access_token, data=body, content_type="application/json; charset=UTF-8", opener=opener)
    readback = await_processed_readback(lambda: _video_readback(access_token, video_id, opener=opener), expected_channel_id=expected_channel_id)
    privacy = str((readback.get("status") or {}).get("privacyStatus", "")).strip()
    if privacy != "public":
        raise RuntimeError(f"YouTube privacy reconciliation failed: expected public, got {privacy or '<none>'}")
    return readback

def _verify_receipt(token, video_id, channel_id, content_id, privacy, publish_at, opener):
    """A provider lookup must never publish a draft or move a scheduled release."""
    row = await_processed_readback(lambda: _video_readback(token, video_id, opener=opener),
                                   expected_channel_id=channel_id)
    if row.get("id") != video_id or not _matches((row.get("snippet") or {}).get("description", ""), content_id):
        raise RuntimeError("provider recovery marker or video mismatch")
    status = row.get("status") or {}
    if status.get("uploadStatus") != "processed":
        raise RuntimeError("provider upload is not processed")
    if status.get("privacyStatus") != ("private" if publish_at else privacy):
        raise RuntimeError("provider visibility differs from request; reconcile without mutation")
    actual = status.get("publishAt")
    if bool(actual) != bool(publish_at) or (actual and datetime.fromisoformat(actual) != datetime.fromisoformat(publish_at)):
        raise RuntimeError("provider schedule differs from request")
    return row


def recover_provider_video(*, client_id: str, client_secret: str, refresh_token: str, expected_channel_id: str, content_id: str, video_id: str, opener=urllib.request.urlopen) -> dict[str, Any]:
    access_token = refresh_access_token(client_id=client_id, client_secret=client_secret, refresh_token=refresh_token, opener=opener)
    ensure_authorized_channel(_authorized_channel(access_token, opener=opener), expected_channel_id)
    readback = _verify_receipt(access_token, video_id, expected_channel_id, content_id, "public", None, opener)
    return {"state": "ALREADY_PROVIDER_VERIFIED", "video_id": video_id, "readback": readback}


def publish_from_r2(*, client_id: str, client_secret: str, refresh_token: str, expected_channel_id: str, content_id: str, r2_url: str, title: str, description: str, privacy_status: str = "public", publish_at: str | None = None, opener=urllib.request.urlopen) -> dict[str, Any]:
    access_token = refresh_access_token(client_id=client_id, client_secret=client_secret, refresh_token=refresh_token, opener=opener)
    channel = ensure_authorized_channel(_authorized_channel(access_token, opener=opener), expected_channel_id)
    uploads_playlist = (((channel.get("contentDetails") or {}).get("relatedPlaylists") or {}).get("uploads"))
    if not uploads_playlist:
        raise RuntimeError("authorized channel did not expose an uploads playlist")
    existing = find_existing_content_across_pages(lambda page_token: _playlist_items(access_token, str(uploads_playlist), page_token=page_token, opener=opener), content_id)
    if existing:
        readback = _verify_receipt(access_token, existing, expected_channel_id, content_id, privacy_status, publish_at, opener)
        return {"state": "ALREADY_PROVIDER_VERIFIED", "video_id": existing, "readback": readback}
    video_bytes = _download(r2_url, opener=opener)
    if not video_bytes:
        raise RuntimeError("R2 media download returned empty content")
    upload = _upload(access_token=access_token, title=title, description=description, content_id=content_id, video_bytes=video_bytes, privacy_status=privacy_status, publish_at=publish_at, opener=opener)
    video_id = str(upload.get("id", ""))
    if not video_id:
        raise RuntimeError(f"YouTube upload returned no video id: {upload}")
    readback = _verify_receipt(access_token, video_id, expected_channel_id, content_id, privacy_status, publish_at, opener)
    return {"state": "PROVIDER_VERIFIED", "video_id": video_id, "readback": readback}
