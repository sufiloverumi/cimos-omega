from cimos_control.autonomous_producer import build_autonomous_render_payload
from cimos_control.render_contract import RenderJob


def _scene(i):
    start=i*5.5; end=(i+1)*5.5
    return {"start_seconds":start,"end_seconds":end,"caption":f"Miko scene {i+1}","visual_intent":f"Miko performs story action {i+1}","asset_type":"video","asset":{"asset_id":f"anim-{i}","rights_basis":"GENERATED","source":f"generated://anim-{i}","commercial_use":True},"motion_treatment":"character action plus camera motion","sfx_cue":"story_hit","visual_match_score":0.94,"visual_url":f"https://example.com/anim-{i}.mp4","sfx_url":f"https://example.com/sfx-{i}.wav"}


def animation_input():
    script="Miko crossed the powerless city carrying the last glowing seed. The greenhouse beacon flickered beyond the empty rail line. He used his remaining battery to open the sealed door. Inside, the soil was dry and the pumps were silent. Miko connected his battery to the irrigation controls. The seed opened as water returned to the roots. His lights faded just before sunrise. Then the new plant captured the first light and sent a tiny charge back through the greenhouse cable. Miko's eyes turned on again."
    return {
        "demand":{"demand_id":"DEM-ANIM-001","channel_key":"DAAS-ANIMATIONS","state":"NEXT_REQUIRED","target_publish_slot":"10:00","attempt":1},
        "context":{"recent_titles":[],"recent_topics":[],"recent_hooks":[{"hook":"What if one robot had to choose between power and a seed?","hook_family":"question","opening_visual_pattern":"robot_closeup","opening_audio_pattern":"soft_beep"}],"recent_openings":[{"opening_visual_pattern":"robot_closeup","opening_audio_pattern":"soft_beep"}]},
        "creative":{"topic":"Miko and the last seed","editorial_angle":"sacrifice creates renewal","hook":"The last light in the city was inside a seed.","script":script,"source_evidence_count":1,"opening_visual_pattern":"blackout_city_seed_glow","series_id":"MIKO-001","part_number":1},
        "scenes":[_scene(i) for i in range(10)],
        "audio":{"voice_url":"https://example.com/miko-voice.wav","voice_style":"expressive cinematic storyteller","bgm_url":"https://example.com/miko-score.wav","sfx_cues":["blackout","servo","seed_shimmer","battery_warning"],"opening_audio_pattern":"power_cut_seed_shimmer"},
        "captions":[{"start_seconds":0,"end_seconds":3,"text":"The city lost its light"},{"start_seconds":3,"end_seconds":6,"text":"One seed still glowed"}],
        "packaging":{"title":"The Robot Who Gave His Last Charge #Shorts","description":"An original animated micro-story about Miko, one seed, and a final choice.","seo_primary_query":"short animated robot story","thumbnail_promise":"ONE LAST CHARGE","hashtags":["#Animation","#ShortStory","#Robot"],"first_frame_matches_content":True},
        "compliance":{"original_creation":True,"third_party_material":False,"substantive_transformation":False,"mass_produced_template":False,"realistic_ai_or_alteration":False,"misleading_metadata":False,"fabricated_real_person_claim":False,"rights_cleared":True,"recent_content_similarity":0.18,"ai_disclosure_decision":"NOT_REQUIRED","original_script":True,"distinct_editorial_angle":True,"template_only_editing":False,"editing_variation_score":0.9,"audio_layering":True,"human_review_recorded":False,"third_party_ip_present":False,"ip_rights_basis":"GENERATED","recognizable_fictional_character_ip":False,"unlicensed_brand_asset":False,"real_person_likeness":False,"likeness_consent":False,"paid_or_sponsored":False,"commercial_disclosure_visual":False,"commercial_disclosure_audio":False,"commercial_disclosure_early":False},
    }


def test_animation_handoff_contains_story_audio_sync_and_series_metadata():
    payload=build_autonomous_render_payload(animation_input())
    job=RenderJob.from_dict(payload)
    assert job.channel_key=="DAAS-ANIMATIONS"
    assert job.bgm_status=="PASS"
    assert job.sfx_status=="PASS"
    assert job.sync_status=="PASS"
    assert job.story_visual_status=="PASS"
    assert job.series_id=="MIKO-001"
    assert len(job.scene_manifest)>=6
