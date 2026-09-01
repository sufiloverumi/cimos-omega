from cimos_control.quality_contract import QUALITY_STANDARD
from cimos_control.render_cli import build_completion_metadata
from cimos_control.render_contract import RenderEvidence, RenderJob


def _legacy_job():
    return RenderJob.from_dict({
        "content_id": "CIMOS-TEST-001",
        "channel_key": "DAAS-CLIPS",
        "voice_url": "https://example.com/voice.wav",
        "script": "A valid script.",
        "scene_manifest": [],
        "visual_profile": {},
        "title": "A valid title #Shorts",
        "description": "A valid description",
        "publish_slot": "08:30",
        "attempt": 1,
        "claim_token": "claim-1",
    })


def _evidence():
    return RenderEvidence(
        width=1080,
        height=1920,
        video_codec="h264",
        audio_codec="aac",
        has_audio=True,
        duration_seconds=60.0,
        file_size=123456,
        output_path="/tmp/out.mp4",
    )


def test_legacy_completion_shape_remains_compatible():
    metadata = build_completion_metadata(_legacy_job(), _evidence())
    assert metadata["content_id"] == "CIMOS-TEST-001"
    assert "quality_standard" not in metadata
    assert "viewer_intent" not in metadata


def test_vnext_completion_includes_quality_version_av_gates_and_intent_metadata():
    payload = {
        "content_id": "CIMOS-TEST-002",
        "channel_key": "DAAS-CLIPS",
        "voice_url": "https://example.com/voice.wav",
        "script": "A valid script.",
        "scene_manifest": [],
        "visual_profile": {},
        "title": "A valid title #Shorts",
        "description": "A valid description",
        "publish_slot": "08:30",
        "attempt": 1,
        "claim_token": "claim-2",
        "quality_standard": QUALITY_STANDARD,
        "viewer_intent": "Understand the satisfying mechanics of small systems",
        "seo_primary_query": "satisfying engineering systems",
        "thumbnail_promise": "3 tiny systems working perfectly",
        "quality_evidence": {
            "INTENT_QA": "PASS",
            "SCRIPT_QA": "PASS",
            "VOICE_QA": "PASS",
            "VISUAL_QA": "PASS",
            "CAPTION_QA": "PASS",
            "SEO_QA": "PASS",
            "METADATA_QA": "PASS",
            "RIGHTS_QA": "PASS",
            "POLICY_QA": "PASS",
            "ORIGINALITY_QA": "PASS"
        },
    }
    metadata = build_completion_metadata(RenderJob.from_dict(payload), _evidence())
    assert metadata["quality_standard"] == QUALITY_STANDARD
    assert metadata["quality_gates"]["FORMAT_QA"] == "PASS"
    assert metadata["quality_gates"]["AUDIO_QA"] == "PASS"
    assert metadata["vnext_certification_candidate"] is True
    assert metadata["viewer_intent"] == payload["viewer_intent"]
    assert metadata["seo_primary_query"] == payload["seo_primary_query"]
    assert metadata["thumbnail_promise"] == payload["thumbnail_promise"]
