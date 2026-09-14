from pathlib import Path


def _text(name: str) -> str:
    return Path(f'.github/workflows/{name}').read_text()


def test_facebook_native_publish_requires_exact_project2_route_certification():
    text = _text('native-facebook-reel-publish.yml')
    assert 'content_id' in text
    assert 'actions/checkout@v4' in text
    assert 'ops/project2_route_certification/${CONTENT_ID}.json' in text
    assert 'PUBLISH_ELIGIBLE' in text
    assert 'project2-royal7-facebook' in text
    assert 'ROYAL7_FACEBOOK' in text
    assert 'provider_identity' in text
    assert 'META_PAGE_ID' in text


def test_tiktok_native_publish_requires_exact_project2_route_certification_and_creator_identity():
    text = _text('native-tiktok-publish.yml')
    assert 'content_id' in text
    assert 'actions/checkout@v4' in text
    assert 'ops/project2_route_certification/${CONTENT_ID}.json' in text
    assert 'PUBLISH_ELIGIBLE' in text
    assert 'project2-millionluxury9-tiktok' in text
    assert 'MILLIONLUXURY9_TIKTOK' in text
    assert 'creator_username' in text
    assert 'millionluxury9' in text
