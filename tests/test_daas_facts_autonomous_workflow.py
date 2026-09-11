from pathlib import Path


def test_autonomous_cell_is_make_independent_and_fail_closed():
    text = Path('.github/workflows/daas-facts-autonomous-cell.yml').read_text(encoding='utf-8')
    assert 'CIMOS_RENDER_COMPLETE_URL' not in text
    assert 'make.com' not in text.lower()
    assert 'hook.us2.make.com' not in text.lower()
    assert 'espeak' not in text.lower()
    assert 'kokoro-onnx' in text
    assert 'analyze_voice_naturalness' in text
    assert '--privacy-status public' in text
    assert 'youtube_direct_cli' in text
    assert '.cimos-provider-ledger' in text
    assert 'ALREADY_PROVIDER_VERIFIED' in text
    assert 'processingStatus' in text
    assert 'ops/daas_facts_autopilot_state.json' in text
    assert 'ops/provider_ledger/DAAS-FACTS' in text
    assert 'aws s3 cp' in text
    assert 'R2_PUBLIC_BASE' in text
    assert "cron: '15 16 * * *'" in text
    assert "cron: '0 22 * * *'" in text
    assert "cron: '0 4 * * *'" in text
