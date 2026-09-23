import io
import json
import zipfile
import urllib.error

import pytest
from pathlib import Path

from cimos_control import three_channel_buffer_launch as launch


def _certified_zip(channel_key: str, content_id: str) -> bytes:
    media_name = f"{content_id}.mp4"
    manifest = {
        "channel_key": channel_key,
        "content_id": content_id,
        "status": "READY",
        "final_av_qa_status": "FINAL_AV_QA_PASS",
        "vnext_certified": True,
        "durable_media_name": media_name,
    }
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(f"{content_id}.json", json.dumps(manifest))
        archive.writestr(media_name, b"certified-video")
    return buffer.getvalue()


def test_find_certified_renders_uses_only_pinned_artifact_ids(monkeypatch):
    pins = {
        "101": ("DAAS-BUSINESS", "BUSINESS-1"),
        "102": ("DAAS-FACTS", "FACTS-1"),
        "103": ("MONEY-SYSTEMS", "MONEY-1"),
    }
    calls = []

    def fake_github_json(path: str) -> dict:
        calls.append(path)
        assert path.startswith("actions/artifacts/"), "broad artifact scans are not allowed for a certified launch"
        artifact_id = path.rsplit("/", 1)[-1]
        return {
            "id": int(artifact_id),
            "expired": False,
            "archive_download_url": f"https://artifacts.example/{artifact_id}.zip",
            "workflow_run": {"id": int(artifact_id) + 1000},
        }

    def fake_github_bytes(url: str) -> bytes:
        artifact_id = url.rsplit("/", 1)[-1].split(".", 1)[0]
        channel_key, content_id = pins[artifact_id]
        return _certified_zip(channel_key, content_id)

    monkeypatch.setenv("CERTIFIED_ARTIFACT_IDS", ",".join(pins))
    monkeypatch.setattr(launch, "github_json", fake_github_json)
    monkeypatch.setattr(launch, "github_artifact_bytes", lambda artifact_id: fake_github_bytes(f"https://artifacts.example/{artifact_id}.zip"))

    found = launch.find_certified_renders()

    assert set(found) == set(launch.TARGETS)
    assert calls == [f"actions/artifacts/{artifact_id}" for artifact_id in pins]
    assert {key: value["artifact_id"] for key, value in found.items()} == {
        "DAAS-BUSINESS": "101",
        "DAAS-FACTS": "102",
        "MONEY-SYSTEMS": "103",
    }


def test_launch_workflow_pins_the_three_approved_certified_artifacts():
    workflow = Path(".github/workflows/three-channel-buffer-launch.yml").read_text(encoding="utf-8")

    assert "CERTIFIED_ARTIFACT_IDS: 10655978704,10657449554,10731054108" in workflow


def test_pinned_artifact_download_error_names_the_exact_artifact(monkeypatch):
    monkeypatch.setenv("CERTIFIED_ARTIFACT_IDS", "101,102,103")
    monkeypatch.setattr(
        launch,
        "github_json",
        lambda path: {
            "id": int(path.rsplit("/", 1)[-1]),
            "expired": False,
            "archive_download_url": f"https://artifacts.example/{path.rsplit('/', 1)[-1]}.zip",
            "workflow_run": {"id": 1},
        },
    )

    def fail_download(url: str) -> bytes:
        raise urllib.error.HTTPError(url, 403, "Forbidden", {}, None)

    monkeypatch.setattr(launch, "github_artifact_bytes", lambda artifact_id: fail_download(f"https://artifacts.example/{artifact_id}.zip"))

    with pytest.raises(RuntimeError, match="CERTIFIED_ARTIFACT_READ_FAILED artifact_id=101"):
        launch.find_certified_renders()


def test_github_artifact_bytes_uses_gh_api_without_redirected_auth(monkeypatch):
    calls = []

    def fake_run(command, *, capture_output, check):
        calls.append((command, capture_output, check))
        return type("Result", (), {"stdout": b"artifact-zip"})()

    monkeypatch.setattr(launch.subprocess, "run", fake_run)

    assert launch.github_artifact_bytes("101") == b"artifact-zip"
    assert calls == [
        (
            ["gh", "api", "repos/sufiloverumi/cimos-omega/actions/artifacts/101/zip"],
            True,
            True,
        )
    ]
