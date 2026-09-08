import pytest

from cimos_control.producer_seed import SeedBuildError, build_producer_input_from_seed


def seed(channel="DAAS-BUSINESS"):
    return {
        "demand_id": "BOOT-TEST-001",
        "channel_key": channel,
        "topic": "customer support handoff",
        "editorial_angle": "show one practical operating improvement",
        "hook": "What if one handoff fixed your support backlog?",
        "script": "A support backlog often grows because nobody owns the handoff between intake and resolution. Start by defining one clear owner for every new request. Add a short triage rule that separates urgent issues from normal questions. Then record the next action in one shared place so work cannot disappear between tools. Finally, review unresolved requests at the same time each day. This is not complicated automation. It is a small operating system that makes responsibility visible, reduces duplicate replies, and helps a small team answer customers consistently without adding another meeting.",
        "title": "Fix the Support Handoff That Creates Backlogs #Shorts",
        "description": "A practical workflow for clearer customer-support ownership and faster follow-through.",
        "seo_primary_query": "customer support handoff workflow",
        "thumbnail_promise": "FIX THE HANDOFF",
        "opening_visual_pattern": "ticket_queue_split_screen",
        "opening_audio_pattern": "single_notification_then_bass_pulse",
        "scene_prompts": [
            "A crowded support inbox with unresolved tickets stacking up, no logos or people",
            "One request moving into a clearly marked owner lane",
            "Urgent and normal requests separating into two visual paths",
            "A shared next-action board with one highlighted task",
            "A clean daily review dashboard showing fewer unresolved items",
            "A before-and-after support flow with duplicate work disappearing",
            "A calm organized support queue ending with a clear next action",
        ],
        "source_evidence_count": 0,
    }


def test_seed_builds_local_generated_media_contract():
    payload = build_producer_input_from_seed(seed())
    assert payload["demand"]["state"] == "NEXT_REQUIRED"
    assert payload["audio"]["voice_url"].startswith("localgen://voice/")
    assert payload["audio"]["bgm_url"].startswith("localgen://bgm/")
    assert len(payload["scenes"]) == 7
    assert all(scene["visual_url"].startswith("localgen://scene/") for scene in payload["scenes"])
    assert all(scene["asset"]["rights_basis"] == "GENERATED" for scene in payload["scenes"])
    assert all(scene["visual_intent"] for scene in payload["scenes"])
    assert all(scene["asset_type"] == "image" for scene in payload["scenes"])


def test_animation_seed_has_sfx_on_every_story_scene():
    data = seed("DAAS-ANIMATIONS")
    data["hook"] = "What if the last light in a city fit inside one tiny robot?"
    payload = build_producer_input_from_seed(data)
    assert len(payload["scenes"]) >= 6
    assert all(scene["sfx_url"].startswith("localgen://sfx/") for scene in payload["scenes"])
    assert payload["audio"]["bgm_url"].startswith("localgen://bgm/")


def test_seed_rejects_real_person_or_brand_prompting():
    data = seed()
    data["scene_prompts"][0] = "Photorealistic Elon Musk holding an Apple iPhone logo"
    with pytest.raises(SeedBuildError, match="real-person or branded/IP cue"):
        build_producer_input_from_seed(data)


def test_seed_allows_descriptive_negation_of_branding():
    data = seed("DAAS-LUXURY")
    data["script"] += " True elegance requires no flashy logo and no visible trademark."
    data["scene_prompts"][0] = "Original luxury craftsmanship scene with no flashy logo and no visible trademark"
    payload = build_producer_input_from_seed(data)
    assert payload["compliance"]["third_party_ip_present"] is False
    assert payload["compliance"]["unlicensed_brand_asset"] is False


def test_finance_seed_requires_source_evidence():
    data = seed("DAAS-FINANCE")
    data["hook"] = "Warning: one ratio can change a rental loan decision."
    with pytest.raises(SeedBuildError, match="source evidence"):
        build_producer_input_from_seed(data)
