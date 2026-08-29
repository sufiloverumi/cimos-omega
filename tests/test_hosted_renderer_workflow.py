from pathlib import Path


def test_hosted_renderer_workflow_is_manual_and_secret_driven():
    text = Path('.github/workflows/hosted-renderer.yml').read_text()
    assert 'workflow_dispatch:' in text
    assert 'cron:' not in text
    assert "python-version: '3.12'" in text
    assert 'CIMOS_RENDER_CLAIM_URL' in text
    assert 'CIMOS_RENDER_COMPLETE_URL' in text
    assert 'CIMOS_RENDER_SHARED_SECRET' in text
    assert 'cimos-render-worker' in text
    assert 'ffmpeg -version' in text
