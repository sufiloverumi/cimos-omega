from cimos_control.quality_contract import QUALITY_STANDARD
from cimos_control.render_cli import build_completion_metadata
from cimos_control.render_contract import RenderEvidence, RenderJob
from cimos_control.voice_qa import VoiceQAResult


def _job() -> RenderJob:
    quality={"INTENT_QA":"PASS","SCRIPT_QA":"PASS","VOICE_QA":"PASS","VISUAL_QA":"PASS","CHANNEL_DNA_QA":"PASS","HOOK_DIVERSITY_QA":"PASS","CAPTION_QA":"PASS","SEO_QA":"PASS","METADATA_QA":"PASS","RIGHTS_QA":"PASS","POLICY_QA":"PASS","ORIGINALITY_QA":"PASS","YOUTUBE_AUTHENTICITY_QA":"PASS","REUSE_TRANSFORMATION_QA":"PASS","AI_DISCLOSURE_QA":"PASS","MISLEADING_CONTENT_QA":"PASS","MASS_PRODUCTION_QA":"PASS","HUMAN_VALUE_QA":"PASS","IP_QA":"PASS","LIKENESS_QA":"PASS","COMMERCIAL_DISCLOSURE_QA":"PASS"}
    return RenderJob.from_dict({
        "content_id": "CIMOS-VOICE-001", "channel_key": "DAAS-CLIPS",
        "voice_url": "https://example.com/voice.wav", "script": "A valid script.",
        "scene_manifest": [], "visual_profile": {}, "title": "A valid title #Shorts",
        "description": "A valid description", "publish_slot": "10:00", "attempt": 1,
        "claim_token": "claim-voice", "quality_standard": QUALITY_STANDARD,
        "viewer_intent": "Learn something useful", "seo_primary_query": "useful short",
        "thumbnail_promise": "Useful answer", "quality_evidence": quality,
        "channel_genre": "satisfying_visual_clips",
        "hook": "Watch this tiny mechanism lock into place.",
        "hook_family": "demonstration",
        "recent_hooks": [{"hook":"What if one tiny gear controls the whole motion?","hook_family":"question","opening_visual_pattern":"macro_gear_spin","opening_audio_pattern":"metal_tick"}],
        "opening_visual_pattern": "mechanism_snap_close",
        "opening_audio_pattern": "precision_click_hit",
    })


def _render() -> RenderEvidence:
    return RenderEvidence(width=1080,height=1920,video_codec="h264",audio_codec="aac",has_audio=True,duration_seconds=60.0,file_size=1000,output_path="/tmp/out.mp4")


def _voice(passed: bool) -> VoiceQAResult:
    return VoiceQAResult(passed=passed,duration_seconds=50.0,rms_db_std=12.0,speech_fraction=0.8,pause_count=10,max_pause_seconds=0.5,pitch_median_hz=210.0,pitch_iqr_hz=80.0,static_pitch_fraction=0.1,clipping_fraction=0.0,reasons=() if passed else ("pitch_too_static",))


def test_acoustic_failure_overrides_claimed_voice_pass() -> None:
    metadata = build_completion_metadata(_job(), _render(), _voice(False))
    assert metadata["quality_gates"]["VOICE_QA"] == "FAIL"
    assert metadata["vnext_certification_candidate"] is False
    assert metadata["acoustic_voice_qa"]["passed"] is False


def test_acoustic_pass_is_persisted() -> None:
    metadata = build_completion_metadata(_job(), _render(), _voice(True))
    assert metadata["quality_gates"]["VOICE_QA"] == "PASS"
    assert metadata["acoustic_voice_qa"]["pitch_iqr_hz"] == 80.0
