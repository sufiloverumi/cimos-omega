from pathlib import Path


def _text(name: str) -> str:
    return Path('.github/workflows', name).read_text(encoding='utf-8')


def test_facebook_native_workflow_requires_route_preflight():
    text = _text('native-facebook-reel-publish.yml')
    assert 'content_id:' in text
    assert 'ops/routes/publish_routes.json' in text
    assert 'ops/project2_rendered/${CONTENT_ID}.json' in text
    assert 'evaluate_route_eligibility' in text
    assert 'verify_provider_identity' in text
    assert 'ROYAL7_FACEBOOK' in text


def test_tiktok_native_workflow_requires_route_preflight():
    text = _text('native-tiktok-publish.yml')
    assert 'content_id:' in text
    assert 'ops/routes/publish_routes.json' in text
    assert 'ops/project2_rendered/${CONTENT_ID}.json' in text
    assert 'evaluate_route_eligibility' in text
    assert 'verify_provider_identity' in text
    assert 'MILLIONLUXURY9_TIKTOK' in text
