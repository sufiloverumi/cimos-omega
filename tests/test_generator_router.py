import pytest

from cimos_control.generator_router import ProviderFailure, build_deterministic_seed, generate_with_failover


def test_gemini_failure_falls_through_to_openai_without_consuming_channel_attempt():
    calls = []
    def gemini(_request):
        calls.append("gemini")
        raise ProviderFailure("gemini", "429")
    def openai(request):
        calls.append("openai")
        return {"seed": {"ok": True}, "channel_attempt": request["channel_attempt"]}
    result = generate_with_failover(channel_key="DAAS-TECH", demand_id="TEST-1", channel_attempt=2, providers=[("gemini", gemini), ("openai", openai)])
    assert calls == ["gemini", "openai"]
    assert result["provider"] == "openai"
    assert result["channel_attempt"] == 2


def test_both_external_providers_failing_uses_deterministic_fallback():
    def down(name):
        def _provider(_request):
            raise ProviderFailure(name, "unavailable")
        return _provider
    result = generate_with_failover(channel_key="DAAS-BUSINESS", demand_id="TEST-2", channel_attempt=1, providers=[("gemini", down("gemini")), ("openai", down("openai"))])
    assert result["provider"] == "cimos-deterministic"
    assert result["channel_attempt"] == 1
    assert result["seed"]["channel_key"] == "DAAS-BUSINESS"


def test_deterministic_seed_meets_core_creative_contract():
    seed = build_deterministic_seed("DAAS-FACTS", "TEST-3")
    assert seed["demand_id"] == "TEST-3"
    assert seed["channel_key"] == "DAAS-FACTS"
    assert 130 <= len(seed["script"].split()) <= 150
    assert seed["hook"].endswith("?")
    assert len(seed["scene_prompts"]) == 7


def test_unknown_channel_fails_closed():
    with pytest.raises(ValueError, match="unknown channel"):
        build_deterministic_seed("DAAS-NOT-REAL", "TEST-4")


def test_registered_fleet_aliases_resolve_to_canonical_producer_dna():
    from cimos_control.generator_router import build_deterministic_seed
    assert build_deterministic_seed("SIGNAL-FILES","D1")["channel_key"] == "SIGNAL-FILES"
    assert build_deterministic_seed("MONEY-SYSTEMS","D2")["channel_key"] == "MONEY-SYSTEMS"
    assert build_deterministic_seed("DAAS-SIDE-HUSTLES","D3")["channel_key"] == "DAAS-SIDE-HUSTLES"
