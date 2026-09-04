import pytest

from cimos_control.affiliate_contract import ELEVENLABS_AFFILIATE_URL, ELEVENLABS_DISCLOSURE
from cimos_control.quality_contract import QUALITY_STANDARD
from cimos_control.render_cli import build_completion_metadata
from cimos_control.render_contract import RenderContractError, RenderEvidence, RenderJob


def _policy_gates():
    return {"YOUTUBE_AUTHENTICITY_QA":"PASS","REUSE_TRANSFORMATION_QA":"PASS","AI_DISCLOSURE_QA":"PASS","MISLEADING_CONTENT_QA":"PASS","MASS_PRODUCTION_QA":"PASS","HUMAN_VALUE_QA":"PASS","IP_QA":"PASS","LIKENESS_QA":"PASS","COMMERCIAL_DISCLOSURE_QA":"PASS"}


def _payload():
    quality={"INTENT_QA":"PASS","SCRIPT_QA":"PASS","VOICE_QA":"PASS","VISUAL_QA":"PASS","CAPTION_QA":"PASS","SEO_QA":"PASS","METADATA_QA":"PASS","RIGHTS_QA":"PASS","POLICY_QA":"PASS","ORIGINALITY_QA":"PASS","CHANNEL_DNA_QA":"PASS","HOOK_DIVERSITY_QA":"PASS"}; quality.update(_policy_gates())
    return {
        "content_id":"CIMOS-AFF-001","channel_key":"DAAS-BUSINESS","voice_url":"https://example.com/voice.wav",
        "script":"A valid affiliate script.","scene_manifest":[],"visual_profile":{},"title":"Natural AI Voice QA #Shorts",
        "description":"Useful editorial content with a disclosed affiliate link.","publish_slot":"10:00","attempt":1,"claim_token":"aff-claim-1",
        "quality_standard":QUALITY_STANDARD,"quality_evidence":quality,
        "viewer_intent":"Creators evaluating natural AI narration for faceless content","seo_primary_query":"faceless YouTube channel automation tools","thumbnail_promise":"VOICE QA MATTERS",
        "channel_genre":"small_business_systems","hook":"One bad voice choice can make useful content feel untrustworthy.","hook_family":"direct_statement",
        "recent_hooks":[{"hook":"What if your AI voice is costing you retention?","hook_family":"question","opening_visual_pattern":"waveform_zoom","opening_audio_pattern":"ui_click_rise"}],
        "opening_visual_pattern":"voice_comparison_split","opening_audio_pattern":"voice_switch_hit",
        "monetization_type":"AFFILIATE","affiliate_provider":"ELEVENLABS","affiliate_url":ELEVENLABS_AFFILIATE_URL,
        "cta_variant":"VOICE_QA_A","affiliate_disclosure":ELEVENLABS_DISCLOSURE,
    }


def _evidence():
    return RenderEvidence(width=1080,height=1920,video_codec="h264",audio_codec="aac",has_audio=True,duration_seconds=60.0,file_size=123456,output_path="/tmp/out.mp4")


def test_valid_affiliate_render_job_is_accepted_and_propagated():
    metadata=build_completion_metadata(RenderJob.from_dict(_payload()),_evidence())
    assert metadata["monetization_type"]=="AFFILIATE"
    assert metadata["affiliate_provider"]=="ELEVENLABS"
    assert metadata["affiliate_url"]==ELEVENLABS_AFFILIATE_URL
    assert metadata["cta_variant"]=="VOICE_QA_A"
    assert metadata["affiliate_disclosure"]==ELEVENLABS_DISCLOSURE


def test_wrong_affiliate_url_fails_before_render():
    payload=_payload(); payload["affiliate_url"]="https://elevenlabs.io/"
    with pytest.raises(RenderContractError,match="affiliate"):
        RenderJob.from_dict(payload)


def test_partial_affiliate_metadata_fails_before_render():
    payload=_payload(); payload.pop("affiliate_disclosure")
    with pytest.raises(RenderContractError,match="affiliate"):
        RenderJob.from_dict(payload)
