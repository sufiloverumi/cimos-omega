from pathlib import Path


def test_live_daas_facts_renderer_uses_typography_v2_contract():
    workflow = Path('.github/workflows/daas-facts-autonomous-cell.yml').read_text()
    assert 'fit_headline_layout' in workflow
    assert 'caption_style_v2' in workflow
    assert 'build_ass_captions_v2' in workflow
    assert 'CIMOS_TYPOGRAPHY_V2_ASS' in workflow
    assert "textwrap.wrap(beat['headline'],22)" not in workflow
    assert 'FontSize=20' not in workflow
    assert 'MarginV=150' not in workflow
    assert "d.text((90,1740),'DAAS FACTS'" not in workflow
    assert 'captions.ass' in workflow
    assert 'subtitles=captions.ass' in workflow
    assert 'force_style=' not in workflow
    assert 'caption_canvas' in workflow
    assert 'typography-evidence.json' in workflow
    assert 'typography-frames' in workflow
    assert "typography_status" in workflow
    assert 'TYPOGRAPHY_QA_PASS' in workflow
