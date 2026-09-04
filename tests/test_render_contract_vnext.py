import pytest

from cimos_control.quality_contract import QUALITY_STANDARD
from cimos_control.render_contract import RenderContractError, RenderJob


REGISTRY_CHANNEL_KEYS = (
    "DAAS-CLIPS", "DAAS-BUSINESS", "DAAS-STORIES", "DAAS-LUXURY", "DAAS-VLOGS",
    "DAAS-TECH", "DAAS-ANIMATIONS", "DAAS-PODCAST", "DAAS-FINANCE", "DAAS-SIDEHUSTLES",
    "DAAS-REVIEWS", "DAAS-FACTS", "DAAS-LIVE", "DAAS-REACTS", "DAAS-LIVE-MEDIA-GROUP",
)


def base_payload():
    return {"content_id":"CIMOS-TEST-001","channel_key":"DAAS-CLIPS","voice_url":"https://example.com/voice.wav","script":"A valid script.","scene_manifest":[],"visual_profile":{},"title":"A valid title #Shorts","description":"A valid description","publish_slot":"08:30","attempt":1,"claim_token":"claim-1"}


def _policy_quality_gates():
    return {
        "YOUTUBE_AUTHENTICITY_QA":"PASS","REUSE_TRANSFORMATION_QA":"PASS","AI_DISCLOSURE_QA":"PASS","MISLEADING_CONTENT_QA":"PASS","MASS_PRODUCTION_QA":"PASS",
        "HUMAN_VALUE_QA":"PASS","IP_QA":"PASS","LIKENESS_QA":"PASS","COMMERCIAL_DISCLOSURE_QA":"PASS",
    }


def animation_payload():
    payload=base_payload(); payload["channel_key"]="DAAS-ANIMATIONS"
    payload["scene_manifest"]=[{"start_seconds":i*5.5,"end_seconds":(i+1)*5.5,"caption":f"Beat {i+1}","visual_url":f"https://example.com/scene-{i+1}.mp4","visual_type":"video","visual_match":"PASS","motion_status":"PASS","sfx_url":f"https://example.com/sfx-{i+1}.wav" if i<7 else ""} for i in range(10)]
    payload.update({"bgm_url":"https://example.com/bgm.wav","bgm_status":"PASS","sfx_status":"PASS","sync_status":"PASS","story_visual_status":"PASS","series_id":"test-series","part_number":1,"parts_total":1})
    return payload


def vnext_payload():
    payload=base_payload(); payload["channel_key"]="DAAS-BUSINESS"; payload["quality_standard"]=QUALITY_STANDARD
    quality={"INTENT_QA":"PASS","SCRIPT_QA":"PASS","VOICE_QA":"PASS","VISUAL_QA":"PASS","CHANNEL_DNA_QA":"PASS","HOOK_DIVERSITY_QA":"PASS"}; quality.update(_policy_quality_gates())
    payload["quality_evidence"]=quality
    payload.update({
        "viewer_intent":"Understand why small engineered systems are satisfying to watch",
        "seo_primary_query":"satisfying engineering systems","thumbnail_promise":"3 tiny systems working perfectly",
        "channel_genre":"small_business_systems",
        "hook":"One leaked spreadsheet can cost a small business more than the AI tool saves.","hook_family":"result_first",
        "recent_hooks":[
            {"hook":"What if your AI assistant is storing client data?","hook_family":"question","opening_visual_pattern":"screen_warning_zoom","opening_audio_pattern":"alert_ping"},
            {"hook":"Stop uploading confidential files into unapproved AI tools.","hook_family":"warning","opening_visual_pattern":"file_drop_red","opening_audio_pattern":"warning_hit"},
        ],
        "opening_visual_pattern":"spreadsheet_leak_reveal","opening_audio_pattern":"data_glitch_hit",
    })
    return payload


def test_legacy_payload_still_parses(): assert RenderJob.from_dict(base_payload()).vnext_required is False

def test_all_15_registry_channels_are_allowed_by_render_contract():
    for channel_key in REGISTRY_CHANNEL_KEYS:
        payload=animation_payload() if channel_key=="DAAS-ANIMATIONS" else base_payload(); payload["channel_key"]=channel_key
        assert RenderJob.from_dict(payload).channel_key==channel_key

def test_new_publish_slots_are_allowed():
    for slot in ("08:30","10:00","11:30"):
        payload=base_payload(); payload["publish_slot"]=slot; assert RenderJob.from_dict(payload).publish_slot==slot

def test_old_publish_slots_are_rejected():
    for slot in ("09:15","13:15","18:15"):
        payload=base_payload(); payload["publish_slot"]=slot
        with pytest.raises(RenderContractError): RenderJob.from_dict(payload)

def test_vnext_requires_exact_standard_pre_render_passes_and_intent_metadata():
    job=RenderJob.from_dict(vnext_payload()); assert job.vnext_required is True; assert job.channel_genre=="small_business_systems"; assert job.hook_family=="result_first"; assert job.hook_diversity_status=="PASS"; assert job.opening_uniqueness_status=="PASS"

def test_vnext_missing_channel_dna_evidence_fails_closed():
    payload=vnext_payload(); payload.pop("channel_genre")
    with pytest.raises(RenderContractError,match="channel_genre"): RenderJob.from_dict(payload)

def test_vnext_wrong_genre_fails_closed():
    payload=vnext_payload(); payload["channel_genre"]="cinematic_animation"
    with pytest.raises(RenderContractError,match="genre mismatch"): RenderJob.from_dict(payload)

def test_vnext_repeated_hook_family_fails_closed():
    payload=vnext_payload(); payload["recent_hooks"][-1]["hook"]="One bad AI policy can expose customer data."; payload["recent_hooks"][-1]["hook_family"]="result_first"
    with pytest.raises(RenderContractError,match="hook family repeated"): RenderJob.from_dict(payload)

def test_vnext_near_duplicate_hook_fails_closed():
    payload=vnext_payload(); payload["hook"]="Here are 3 privacy settings you need to change today."; payload["hook_family"]="list"; payload["recent_hooks"]=[{"hook":"Here are three privacy settings you should change today.","hook_family":"list","opening_visual_pattern":"settings_list","opening_audio_pattern":"list_pop"}]
    with pytest.raises(RenderContractError,match="opening too similar"): RenderJob.from_dict(payload)

def test_vnext_repeated_visual_opening_fails_closed():
    payload=vnext_payload(); payload["opening_visual_pattern"]="file_drop_red"
    with pytest.raises(RenderContractError,match="visual opening pattern repeated"): RenderJob.from_dict(payload)

def test_vnext_repeated_audio_opening_fails_closed():
    payload=vnext_payload(); payload["opening_audio_pattern"]="warning_hit"
    with pytest.raises(RenderContractError,match="audio opening pattern repeated"): RenderJob.from_dict(payload)

def test_vnext_missing_opening_pattern_fails_closed():
    payload=vnext_payload(); payload.pop("opening_audio_pattern")
    with pytest.raises(RenderContractError,match="opening_audio_pattern"): RenderJob.from_dict(payload)

def test_vnext_missing_pre_render_gate_fails_closed():
    payload=vnext_payload(); payload["quality_evidence"].pop("MASS_PRODUCTION_QA")
    with pytest.raises(RenderContractError): RenderJob.from_dict(payload)

def test_vnext_missing_viewer_intent_fails_closed():
    payload=vnext_payload(); payload.pop("viewer_intent")
    with pytest.raises(RenderContractError): RenderJob.from_dict(payload)

def test_vnext_missing_seo_query_fails_closed():
    payload=vnext_payload(); payload.pop("seo_primary_query")
    with pytest.raises(RenderContractError): RenderJob.from_dict(payload)

def test_wrong_quality_standard_fails():
    payload=vnext_payload(); payload["quality_standard"]="WRONG"
    with pytest.raises(RenderContractError): RenderJob.from_dict(payload)
