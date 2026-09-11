from pathlib import Path


def test_live_daas_facts_renderer_uses_typography_v2_contract():
    workflow = Path('.github/workflows/daas-facts-autonomous-cell.yml').read_text()
    assert 'fit_headline_layout' in workflow
    assert 'caption_style_v2' in workflow
    assert "textwrap.wrap(beat['headline'],22)" not in workflow
    assert 'FontSize=20' not in workflow
    assert 'MarginV=150' not in workflow
    assert "d.text((90,1740),'DAAS FACTS'" not in workflow
    assert 'CAPTION_FONT_SIZE' in workflow
    assert 'CAPTION_MARGIN_V' in workflow
    assert 'BorderStyle=3' in workflow
    assert 'typography-evidence.json' in workflow
    assert 'typography-frames' in workflow
    assert "typography_status" in workflow
    assert 'TYPOGRAPHY_QA_PASS' in workflow
