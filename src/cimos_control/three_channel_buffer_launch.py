from __future__ import annotations

import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path


REPO = os.environ.get("GITHUB_REPOSITORY", "sufiloverumi/cimos-omega")
API = "https://api.github.com"
BUFFER_API = "https://api.buffer.com"
R2_PUBLIC_BASE = "https://pub-69c8cabe692f4b6cabaefa75a817f184.r2.dev"
TARGETS = {
    "DAAS-FACTS": {"names": {"daasfacts"}, "refresh": "YT_REFRESH_DAAS_FACTS"},
    "DAAS-BUSINESS": {"names": {"daasbusiness"}, "refresh": "YT_REFRESH_DAAS_BUSINESS"},
    "MONEY-SYSTEMS": {"names": {"themoneysystems", "moneysystems"}, "refresh": "YT_REFRESH_MONEY_SYSTEMS"},
}


def compact(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def github_json(path: str) -> dict:
    req = urllib.request.Request(
        f"{API}/repos/{REPO}/{path}",
        headers={
            "Authorization": f"Bearer {os.environ['GH_TOKEN']}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(req, timeout=90) as response:
        return json.loads(response.read().decode())


def github_bytes(url: str) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {os.environ['GH_TOKEN']}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(req, timeout=180) as response:
        return response.read()


def github_artifact_bytes(artifact_id: str) -> bytes:
    result = subprocess.run(
        ["gh", "api", f"repos/{REPO}/actions/artifacts/{artifact_id}/zip"],
        capture_output=True,
        check=True,
    )
    return result.stdout


def certified(doc: dict) -> bool:
    return (
        doc.get("channel_key") in TARGETS
        and doc.get("status") == "READY"
        and doc.get("final_av_qa_status") == "FINAL_AV_QA_PASS"
        and doc.get("vnext_certified") is True
        and bool(str(doc.get("durable_media_name", "")).strip())
        and bool(str(doc.get("content_id", "")).strip())
    )


def find_certified_renders() -> dict[str, dict]:
    found: dict[str, dict] = {}
    pinned = [part.strip() for part in os.environ.get("CERTIFIED_ARTIFACT_IDS", "").split(",") if part.strip()]
    if pinned:
        if len(pinned) != len(set(pinned)) or any(not artifact_id.isdigit() for artifact_id in pinned):
            raise RuntimeError("CERTIFIED_ARTIFACT_IDS_INVALID")
        artifact_batches = [[github_json(f"actions/artifacts/{artifact_id}") for artifact_id in pinned]]
    else:
        artifact_batches = []
        for page in range(1, 8):
            data = github_json(f"actions/artifacts?per_page=100&page={page}")
            artifacts = [
                item for item in data.get("artifacts", [])
                if not item.get("expired") and str(item.get("name", "")).startswith("cimos-durable-outbox-")
            ]
            if not artifacts:
                break
            artifact_batches.append(artifacts)

    for artifacts in artifact_batches:
        for artifact in artifacts:
            if artifact.get("expired"):
                continue
            if len(found) == len(TARGETS):
                return found
            try:
                raw = (
                    github_artifact_bytes(str(artifact["id"]))
                    if pinned
                    else github_bytes(artifact["archive_download_url"])
                )
                with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                    names = archive.namelist()
                    for name in names:
                        if not name.endswith(".json"):
                            continue
                        try:
                            doc = json.loads(archive.read(name))
                        except (KeyError, json.JSONDecodeError, UnicodeDecodeError):
                            continue
                        channel = str(doc.get("channel_key", ""))
                        if channel in found or not certified(doc):
                            continue
                        media_name = Path(str(doc["durable_media_name"])).name
                        members = [member for member in names if Path(member).name == media_name]
                        if len(members) != 1:
                            continue
                        found[channel] = {
                            "artifact_id": str(artifact["id"]),
                            "producer_run_id": str((artifact.get("workflow_run") or {}).get("id", "")),
                            "doc": doc,
                            "media": archive.read(members[0]),
                        }
            except (urllib.error.HTTPError, zipfile.BadZipFile, subprocess.CalledProcessError) as exc:
                if pinned:
                    raise RuntimeError(
                        f"CERTIFIED_ARTIFACT_READ_FAILED artifact_id={artifact.get('id')} error={exc}"
                    ) from exc
                continue
    missing = sorted(set(TARGETS) - set(found))
    if missing:
        raise RuntimeError(f"CERTIFIED_ARTIFACT_NOT_FOUND channels={','.join(missing)}")
    return found

def upload_r2(channel: str, item: dict, work: Path) -> tuple[str, str]:
    doc = item["doc"]
    content_id = str(doc["content_id"])
    prefix = f"cimos/three-channel-launch/{channel}/{content_id}/{os.environ['GITHUB_RUN_ID']}"
    video_path = work / f"{channel}.mp4"
    metadata_path = work / f"{channel}.json"
    video_path.write_bytes(item["media"])
    media_url = f"{R2_PUBLIC_BASE}/{prefix}/video.mp4"
    metadata_url = f"{R2_PUBLIC_BASE}/{prefix}/metadata.json"
    doc.update(media_url=media_url, metadata_url=metadata_url, r2_verified=True)
    metadata_path.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    endpoint = f"https://{os.environ['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com"
    bucket = os.environ.get("R2_BUCKET", "daas-tiktok-media")
    subprocess.run(["aws", "s3", "cp", str(video_path), f"s3://{bucket}/{prefix}/video.mp4", "--endpoint-url", endpoint, "--content-type", "video/mp4", "--only-show-errors"], check=True)
    subprocess.run(["aws", "s3", "cp", str(metadata_path), f"s3://{bucket}/{prefix}/metadata.json", "--endpoint-url", endpoint, "--content-type", "application/json", "--only-show-errors"], check=True)
    for url in (media_url, metadata_url):
        req = urllib.request.Request(url, method="GET", headers={"Range": "bytes=0-0", "User-Agent": "cimos-omega-delivery/1.0"})  # avoid CF 1010
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status not in (200, 206):
                raise RuntimeError(f"R2_PUBLIC_VERIFY_FAILED url={url} status={response.status}")
    return media_url, metadata_url


def buffer_call(query: str, *, max_wait: int = 900, api_key: str | None = None) -> dict:
    deadline = time.time() + max_wait
    while True:
        req = urllib.request.Request(
            BUFFER_API,
            data=json.dumps({"query": query}).encode(),
            headers={"Authorization": f"Bearer {api_key or os.environ['BUFFER_API_KEY']}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as response:
                payload = json.loads(response.read().decode())
        except urllib.error.HTTPError as exc:
            body = exc.read().decode(errors="replace")
            retry = int(exc.headers.get("Retry-After") or 0)
            if exc.code == 429 and retry > 0 and time.time() + retry <= deadline:
                print(f"BUFFER_RATE_LIMIT_WAIT seconds={retry}", flush=True)
                time.sleep(retry + 2)
                continue
            raise RuntimeError(f"BUFFER_HTTP_ERROR status={exc.code} retry_after={retry} body={body[:800]}") from exc
        if payload.get("errors"):
            raise RuntimeError(f"BUFFER_GRAPHQL_ERROR {payload['errors']}")
        return payload.get("data") or {}


def discover_buffer_channels() -> dict[str, dict]:
    orgs = buffer_call("query GetOrganizations { account { organizations { id name } } }")["account"]["organizations"]
    channels = []
    for org in orgs:
        query = 'query GetChannels { channels(input: { organizationId: "' + org["id"] + '" }) { id name displayName service isQueuePaused } }'
        channels.extend(buffer_call(query)["channels"])
    selected = {}
    for key, config in TARGETS.items():
        matches = [
            c for c in channels
            if str(c.get("service", "")).lower() == "youtube"
            and {compact(str(c.get("name", ""))), compact(str(c.get("displayName", "")))} & config["names"]
        ]
        if len(matches) != 1:
            summary = [{"id": c.get("id"), "name": c.get("name"), "displayName": c.get("displayName"), "service": c.get("service")} for c in channels]
            raise RuntimeError(f"BUFFER_CHANNEL_RESOLUTION_FAILED channel={key} matches={len(matches)} inventory={json.dumps(summary)}")
        if matches[0].get("isQueuePaused"):
            raise RuntimeError(f"BUFFER_CHANNEL_QUEUE_PAUSED channel={key}")
        selected[key] = matches[0]
    return selected


def graph_escape(value: str) -> str:
    return json.dumps(value)[1:-1]


def post_title(doc: dict, channel: str) -> str:
    candidates = [doc.get("title"), doc.get("youtube_title")]
    for parent in ("packaging", "seo", "metadata"):
        nested = doc.get(parent)
        if isinstance(nested, dict):
            candidates.append(nested.get("title"))
    title = next((str(x).strip() for x in candidates if str(x or "").strip()), f"{channel}: {doc['content_id']}")
    return title[:100]


def create_buffer_post(channel_id: str, title: str, media_url: str) -> dict:
    query = (
        "mutation CreatePost { createPost(input: {"
        f'text: "{graph_escape(title)}" channelId: "{graph_escape(channel_id)}" '
        "schedulingType: automatic mode: shareNow aiAssisted: true "
        f'assets: [{{ video: {{ url: "{graph_escape(media_url)}" }} }}]'
        "}) { ... on PostActionSuccess { post { id text dueAt status externalLink channelId } } "
        "... on MutationError { message } } }"
    )
    result = buffer_call(query).get("createPost") or {}
    if result.get("message") and not result.get("post"):
        raise RuntimeError(f"BUFFER_CREATE_FAILED {result['message']}")
    post = result.get("post") or {}
    if not post.get("id") or post.get("channelId") != channel_id:
        raise RuntimeError(f"BUFFER_CREATE_INVALID_RESPONSE {json.dumps(result)}")
    return post


def get_buffer_post(post_id: str) -> dict:
    query = f'query GetPost {{ post(input: {{ id: "{graph_escape(post_id)}" }}) {{ id text status externalLink channelId dueAt }} }}'
    return buffer_call(query, max_wait=900).get("post") or {}


def video_id_from_link(link: str) -> str:
    parsed = urllib.parse.urlparse(link)
    if parsed.netloc.endswith("youtu.be"):
        return parsed.path.strip("/").split("/")[0]
    query = urllib.parse.parse_qs(parsed.query)
    if query.get("v"):
        return query["v"][0]
    match = re.search(r"/(?:shorts|embed)/([A-Za-z0-9_-]{6,})", parsed.path)
    return match.group(1) if match else ""


def expected_channel_id(channel: str) -> str:
    path = Path("config/channels") / {"DAAS-FACTS": "daas-facts.json", "DAAS-BUSINESS": "daas-business.json", "MONEY-SYSTEMS": "money-systems.json"}[channel]
    return str(json.loads(path.read_text())["expected_channel_id"])


def youtube_readback(channel: str, video_id: str) -> dict:
    refresh = os.environ[TARGETS[channel]["refresh"]]
    body = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"],
        "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": refresh,
        "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=body, headers={"Content-Type": "application/x-www-form-urlencoded"}, method="POST")
    with urllib.request.urlopen(req, timeout=60) as response:
        access = json.loads(response.read().decode())["access_token"]
    url = "https://www.googleapis.com/youtube/v3/videos?part=id,snippet,status,processingDetails&id=" + urllib.parse.quote(video_id)
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {access}"})
    with urllib.request.urlopen(req, timeout=60) as response:
        items = json.loads(response.read().decode()).get("items", [])
    if len(items) != 1:
        raise RuntimeError(f"YOUTUBE_VIDEO_NOT_FOUND channel={channel} video_id={video_id}")
    item = items[0]
    expected = expected_channel_id(channel)
    if str((item.get("snippet") or {}).get("channelId")) != expected:
        raise RuntimeError(f"YOUTUBE_CHANNEL_MISMATCH channel={channel} expected={expected}")
    status = item.get("status") or {}
    processing = item.get("processingDetails") or {}
    if status.get("privacyStatus") != "public" or status.get("uploadStatus") != "processed" or processing.get("processingStatus") != "succeeded":
        raise RuntimeError(f"YOUTUBE_NOT_PUBLIC_PROCESSED channel={channel} readback={json.dumps(item)}")
    return item


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def main() -> int:
    ledger_path = Path("ops/three_channel_buffer_provider_ledger.json")
    ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else {"schema_version": 1, "channels": {}}
    entries = ledger.setdefault("channels", {})
    if all((entries.get(key) or {}).get("state") == "PROVIDER_VERIFIED_PUBLIC" for key in TARGETS):
        print("THREE_CHANNEL_ALREADY_PROVIDER_VERIFIED")
        return 0
    renders = find_certified_renders()
    channels = discover_buffer_channels()
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for channel in TARGETS:
            entry = entries.setdefault(channel, {})
            try:
                if entry.get("state") == "PROVIDER_VERIFIED_PUBLIC":
                    continue
                render = renders[channel]
                doc = render["doc"]
                if not entry.get("media_url"):
                    media_url, metadata_url = upload_r2(channel, render, work)
                    entry.update(
                        state="R2_VERIFIED",
                        content_id=doc["content_id"],
                        claim_token=doc.get("claim_token"),
                        artifact_id=render["artifact_id"],
                        producer_run_id=render["producer_run_id"],
                        media_url=media_url,
                        metadata_url=metadata_url,
                    )
                    save(ledger_path, ledger)
                if not entry.get("buffer_post_id"):
                    post = create_buffer_post(channels[channel]["id"], post_title(doc, channel), entry["media_url"])
                    entry.update(state="BUFFER_ACCEPTED", buffer_channel_id=channels[channel]["id"], buffer_post_id=post["id"], buffer_status=post.get("status"), external_link=post.get("externalLink"))
                    save(ledger_path, ledger)
                deadline = time.time() + 900
                while time.time() < deadline:
                    post = get_buffer_post(entry["buffer_post_id"])
                    entry.update(buffer_status=post.get("status"), external_link=post.get("externalLink") or entry.get("external_link"))
                    save(ledger_path, ledger)
                    if str(post.get("status", "")).lower() == "sent" and entry.get("external_link"):
                        break
                    time.sleep(30)
                video_id = video_id_from_link(str(entry.get("external_link", "")))
                if not video_id:
                    raise RuntimeError(f"BUFFER_PROVIDER_LINK_PENDING channel={channel} status={entry.get('buffer_status')}")
                readback = None
                deadline = time.time() + 900
                while time.time() < deadline:
                    try:
                        readback = youtube_readback(channel, video_id)
                        break
                    except RuntimeError as exc:
                        if "YOUTUBE_NOT_PUBLIC_PROCESSED" not in str(exc) and "YOUTUBE_VIDEO_NOT_FOUND" not in str(exc):
                            raise
                        time.sleep(30)
                if readback is None:
                    raise RuntimeError(f"YOUTUBE_PROVIDER_VERIFY_TIMEOUT channel={channel} video_id={video_id}")
                entry.update(state="PROVIDER_VERIFIED_PUBLIC", provider="youtube", provider_video_id=video_id, provider_channel_id=expected_channel_id(channel), readback=readback)
                save(ledger_path, ledger)
            except Exception as exc:  # durable partial progress is intentional
                entry.update(state="BLOCKED_RETRYABLE", error=str(exc))
                save(ledger_path, ledger)
                failures.append(f"{channel}: {exc}")
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    print("THREE_CHANNEL_PROVIDER_VERIFIED_PUBLIC")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
