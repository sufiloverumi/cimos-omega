import json
import pytest

from cimos_control.render_cli import build_completion_metadata, load_job_from_environment


def valid_job_json():
    return json.dumps({
        "content_id":"P2-RENDER-001",
        "channel_key":"DAAS-BUSINESS",
        "voice_url":"https://example.com/voice.wav",
        "script":"Check app permissions today.",
        "scene_manifest":[{"text":"Check app permissions"}],
        "visual_profile":{"background":"#08111f","foreground":"#ffffff"},
        "title":"Privacy Settings",
        "description":"Practical privacy tips.",
        "publish_slot":"09:15",
        "attempt":1,
        "claim_token":"claim-abc"
    })


def test_load_job_requires_environment(monkeypatch):
    monkeypatch.delenv("CIMOS_RENDER_JOB_JSON", raising=False)
    with pytest.raises(RuntimeError, match="CIMOS_RENDER_JOB_JSON"):
        load_job_from_environment()


def test_load_job_parses_valid_json(monkeypatch):
    monkeypatch.setenv("CIMOS_RENDER_JOB_JSON", valid_job_json())
    assert load_job_from_environment().content_id == "P2-RENDER-001"


def test_completion_metadata_contains_identity_and_measured_evidence():
    from cimos_control.render_contract import RenderEvidence
    evidence = RenderEvidence(1080,1920,"h264","aac",True,56.5,1234,"/tmp/final.mp4")
    meta = build_completion_metadata(load_job_from_json(valid_job_json()), evidence)
    assert meta["content_id"] == "P2-RENDER-001"
    assert meta["attempt"] == 1
    assert meta["claim_token"] == "claim-abc"
    assert meta["evidence"]["width"] == 1080


def load_job_from_json(raw):
    from cimos_control.render_contract import RenderJob
    return RenderJob.from_dict(json.loads(raw))
