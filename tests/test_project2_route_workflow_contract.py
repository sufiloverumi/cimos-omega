import json
from pathlib import Path


WORKFLOW = Path('.github/workflows/project2-route-certification.yml')


def test_project2_route_workflow_uses_manifest_decision_auth_and_fail_closed_engine():
    text = WORKFLOW.read_text()
    assert 'config/project2-routes.json' in text
    assert 'ops/project2_route_decisions/${CONTENT_ID}.json' in text
    assert 'ops/project2_route_auth_state.json' in text
    assert 'evaluate_publish_eligibility' in text
    assert 'route_certification' in text
    assert 'PUBLISH_ELIGIBLE' in text
    assert 'publish_eligible' in text
    assert 'ops/project2_route_certification/${CONTENT_ID}.json' in text
    assert 'Make' not in text
    assert 'buffer' not in text.lower()


def test_vn004_has_explicit_hold_route_decision_not_implicit_cross_post():
    decision = json.loads(Path('ops/project2_route_decisions/VN-004-AUTO.json').read_text())
    assert decision['content_id'] == 'VN-004-AUTO'
    assert decision['route_id'] == 'project2-royal7-facebook'
    assert decision['content_domain'] == 'small_business'
    assert decision['route_fit_status'] == 'HOLD'
    assert decision['decision_source'] == 'explicit_route_review'


def test_route_auth_state_is_fail_closed_until_provider_certification():
    auth = json.loads(Path('ops/project2_route_auth_state.json').read_text())
    royal7 = auth['routes']['project2-royal7-facebook']
    tiktok = auth['routes']['project2-millionluxury9-tiktok']
    assert royal7['provider_verified'] is False
    assert royal7['authorized_credentials'] == []
    assert tiktok['provider_verified'] is False
    assert tiktok['authorized_credentials'] == []
