from cimos_control.publish_quality_gate import evaluate_publish_quality
from cimos_control.quality_contract import MANDATORY_GATES, QUALITY_STANDARD


def passing_gates():
    return {gate: "PASS" for gate in MANDATORY_GATES}


def test_certified_ready_vnext_is_allowed():
    decision = evaluate_publish_quality({
        "status": "READY",
        "quality_standard": QUALITY_STANDARD,
        "quality_gates": passing_gates(),
        "vnext_certified": True,
    })
    assert decision.allowed is True
    assert decision.status == "READY"


def test_uncertified_ready_vnext_is_held():
    decision = evaluate_publish_quality({
        "status": "READY",
        "quality_standard": QUALITY_STANDARD,
        "quality_gates": passing_gates(),
        "vnext_certified": False,
    })
    assert decision.allowed is False
    assert decision.status == "HOLD_QUALITY"


def test_missing_gate_is_held():
    gates = passing_gates()
    gates.pop("SEO_QA")
    decision = evaluate_publish_quality({
        "status": "READY",
        "quality_standard": QUALITY_STANDARD,
        "quality_gates": gates,
        "vnext_certified": True,
    })
    assert decision.allowed is False
    assert "SEO_QA" in decision.reasons[0] or any("SEO_QA" in reason for reason in decision.reasons)


def test_wrong_version_is_held_for_post_cutover_row():
    decision = evaluate_publish_quality({
        "status": "READY",
        "quality_standard": "WRONG",
        "quality_gates": passing_gates(),
        "vnext_certified": True,
    }, post_cutover=True)
    assert decision.allowed is False
    assert decision.status == "HOLD_QUALITY"


def test_grandfathered_ready_row_is_allowed_to_existing_safety_gates():
    decision = evaluate_publish_quality({"status": "READY"}, grandfathered=True)
    assert decision.allowed is True
    assert decision.status == "READY"
