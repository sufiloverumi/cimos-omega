from cimos_control.autonomous_producer import build_autonomous_render_payload
from cimos_control.channel_dna import CHANNEL_DNA
from cimos_control.generator_router import build_deterministic_seed
from cimos_control.producer_seed import build_producer_input_from_seed


def test_all_15_channels_can_build_render_payload_without_make_or_external_llm():
    assert len(CHANNEL_DNA) == 15
    for index, channel_key in enumerate(CHANNEL_DNA, start=1):
        seed = build_deterministic_seed(channel_key, f"MAKEOFF-{index:02d}")
        source = build_producer_input_from_seed(seed)
        payload = build_autonomous_render_payload(source)
        assert payload["channel_key"] == channel_key
        assert payload["content_id"]
        assert payload["quality_standard"] == "CIMOS-QUALITY-VNEXT-1.0"
        assert len(payload["scene_manifest"]) == 7
