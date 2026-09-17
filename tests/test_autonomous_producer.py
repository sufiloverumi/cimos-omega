import pytest

from cimos_control.autonomous_producer import ProducerBuildError, build_autonomous_render_payload
from cimos_control.render_contract import RenderJob


def _asset(i=1):
    return {"asset_id":f"asset-{i}","rights_basis":"GENERATED","source":f"generated://scene-{i}","commercial_use":True}


def _scene(i=0, start=0.0, end=5.5):
    return {
        "start_seconds":start,"end_seconds":end,"caption":f"Useful beat {i+1}",
        "visual_intent":f"channel-specific proof scene {i+1}","asset_type":"video","asset":_asset(i+1),
        "motion_treatment":"camera push with cutaway","sfx_cue":"impact","visual_match_score":0.91,
        "visual_url":f"https://example.com/scene-{i+1}.mp4","sfx_url":f"https://example.com/sfx-{i+1}.wav",
    }


def base_payload(channel="DAAS-BUSINESS"):
    return {
        "demand":{"demand_id":"DEM-001","channel_key":channel,"state":"NEXT_REQUIRED","target_publish_slot":"08:30","attempt":1},
        "context":{"recent_titles":["How Invoice Automation Works #Shorts"],"recent_topics":["invoice automation"],"recent_hooks":[{"hook":"What if your AI assistant stores client data?","hook_family":"question","opening_visual_pattern":"screen_warning_zoom","opening_audio_pattern":"alert_ping"}],"recent_openings":[{"opening_visual_pattern":"screen_warning_zoom","opening_audio_pattern":"alert_ping"}]},
        "creative":{"topic":"AI customer data controls","editorial_angle":"three operational safeguards small teams can enforce","hook":"One leaked spreadsheet can cost more than the AI tool saves.","script":"Small teams adopt AI quickly, but customer data needs rules. Classify sensitive fields before upload. Restrict which tools staff may use. Define retention and deletion. Review permissions every month. These controls turn vague privacy promises into an accountable workflow and reduce preventable exposure.","source_evidence_count":2,"opening_visual_pattern":"spreadsheet_leak_reveal"},
        "scenes":[_scene(0,0,12),_scene(1,12,24),_scene(2,24,36),_scene(3,36,48),_scene(4,48,56)],
        "audio":{"voice_url":"https://example.com/voice.wav","voice_style":"expressive conversational authority","bgm_url":"https://example.com/bgm.wav","sfx_cues":["impact","ui_click"],"opening_audio_pattern":"data_glitch_hit"},
        "captions":[{"start_seconds":0,"end_seconds":3,"text":"Protect customer data first"},{"start_seconds":3,"end_seconds":6,"text":"Classify before upload"}],
        "packaging":{"title":"3 AI Data Rules Small Teams Can Enforce #Shorts","description":"Three practical controls for small-business AI data handling.","seo_primary_query":"small business AI data privacy","thumbnail_promise":"3 DATA RULES","hashtags":["#AI","#SmallBusiness","#DataPrivacy"],"first_frame_matches_content":True},
        "compliance":{"original_creation":True,"third_party_material":False,"substantive_transformation":False,"mass_produced_template":False,"realistic_ai_or_alteration":False,"misleading_metadata":False,"fabricated_real_person_claim":False,"rights_cleared":True,"recent_content_similarity":0.22,"ai_disclosure_decision":"NOT_REQUIRED","original_script":True,"distinct_editorial_angle":True,"template_only_editing":False,"editing_variation_score":0.82,"audio_layering":True,"human_review_recorded":False,"third_party_ip_present":False,"ip_rights_basis":"GENERATED","recognizable_fictional_character_ip":False,"unlicensed_brand_asset":False,"real_person_likeness":False,"likeness_consent":False,"paid_or_sponsored":False,"commercial_disclosure_visual":False,"commercial_disclosure_audio":False,"commercial_disclosure_early":False},
    }


def test_business_producer_builds_complete_render_job():
    payload=build_autonomous_render_payload(base_payload())
    job=RenderJob.from_dict(payload)
    assert job.channel_key=="DAAS-BUSINESS"
    assert job.vnext_required is True
    assert payload["youtube_policy_evidence"]["ai_disclosure_decision"]=="NOT_REQUIRED"
    assert payload["human_value_ip_evidence"]["human_review_recorded"] is False


def test_validated_producer_stages_certification_gates_for_runtime_completion():
    payload=build_autonomous_render_payload(base_payload())
    gates=payload["quality_evidence"]
    for gate in ("CAPTION_QA","SEO_QA","METADATA_QA","RIGHTS_QA","POLICY_QA","ORIGINALITY_QA"):
        assert gates[gate]=="PASS"


def test_producer_emits_resumable_ace_execution_manifest():
    payload=build_autonomous_render_payload(base_payload())
    manifest=payload["ace_manifest"]
    assert manifest["MISSION_ID"].startswith("MISSION-")
    assert manifest["JOB_ID"]=="DEM-001"
    assert manifest["CONTENT_ID"]==payload["content_id"]
    assert manifest["STATE"]=="RENDER_PENDING"
    assert manifest["NEXT_ACTION"]=="RENDER"
    assert manifest["PROVIDER_ID"]==""
    assert manifest["EVIDENCE_REF"].startswith("producer:")
    assert manifest["ATTEMPT_ID"]=="DEM-001:1"


def test_finance_producer_builds_complete_render_job_with_evidence():
    data=base_payload("DAAS-FINANCE")
    data["creative"].update({"topic":"DSCR loan qualification","editorial_angle":"educational ratio example","hook":"One mistake in this ratio can change whether a rental loan qualifies.","script":"Debt service coverage ratio compares property income with required debt payments. A ratio above one means income exceeds the modeled debt obligation, but lender thresholds and underwriting rules vary. Use the calculation as an educational screening tool, then verify the lender's current requirements before making a financing decision.","source_evidence_count":2})
    data["packaging"].update({"title":"DSCR Loan Ratio Explained Clearly #Shorts","seo_primary_query":"DSCR ratio explained","thumbnail_promise":"DSCR IN 60 SECONDS"})
    payload=build_autonomous_render_payload(data)
    assert RenderJob.from_dict(payload).channel_key=="DAAS-FINANCE"



@pytest.mark.parametrize("route_key", ["SIGNAL-FILES", "MONEY-SYSTEMS", "DAAS-SIDE-HUSTLES"])
def test_fleet_alias_preserves_exact_provider_route_through_render_contract(route_key):
    data=base_payload(route_key)
    payload=build_autonomous_render_payload(data)
    assert payload["channel_key"] == route_key
    assert RenderJob.from_dict(payload).channel_key == route_key

def test_unknown_rights_stops_before_render():
    data=base_payload(); data["compliance"].update({"third_party_ip_present":True,"ip_rights_basis":"UNKNOWN"})
    with pytest.raises(ProducerBuildError, match="rights basis"):
        build_autonomous_render_payload(data)


def test_missing_required_ai_disclosure_stops_before_render():
    data=base_payload(); data["compliance"].update({"realistic_ai_or_alteration":True,"ai_disclosure_decision":"NO"})
    with pytest.raises(ProducerBuildError, match="AI disclosure"):
        build_autonomous_render_payload(data)
