from cimos_control.evidence_policy import (
    EvidenceState,
    assert_not_roleplay_evidence,
    evaluate_provider_record,
    require_evidence,
)


def test_missing_evidence_fails_closed():
    decision = require_evidence(None, claim="published")
    assert decision.state is EvidenceState.UNKNOWN
    assert decision.promotable is False


def test_async_state_is_not_terminal_success():
    decision = require_evidence("sending", claim="published")
    assert decision.state is EvidenceState.PENDING
    assert decision.promotable is False


def test_terminal_provider_evidence_can_promote():
    decision = evaluate_provider_record(
        {"provider_post_id": "post-123", "provider_status": "sent"}
    )
    assert decision.state is EvidenceState.PROVEN
    assert decision.promotable is True


def test_provider_status_without_provider_id_is_not_proof():
    decision = evaluate_provider_record({"provider_status": "sent"})
    assert decision.state is EvidenceState.UNKNOWN
    assert decision.promotable is False


def test_llm_or_roleplay_source_is_never_machine_evidence():
    for source in ("llm", "assistant", "roleplay", "prompt", "narrative"):
        decision = assert_not_roleplay_evidence({"evidence_source": source})
        assert decision.state is EvidenceState.UNKNOWN
        assert decision.promotable is False


def test_machine_source_is_eligible_for_further_evidence_checks():
    decision = assert_not_roleplay_evidence({"evidence_source": "buffer_api"})
    assert decision.state is EvidenceState.PROVEN
    assert decision.promotable is True
