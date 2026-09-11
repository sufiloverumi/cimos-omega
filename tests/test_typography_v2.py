from cimos_control.av_render_v2 import fit_headline_layout, caption_style_v2


def test_headline_layout_stays_within_two_lines_and_safe_width():
    layout = fit_headline_layout("WHY LIGHTNING ARRIVES BEFORE THUNDER")
    assert 1 <= len(layout["lines"]) <= 2
    assert 44 <= layout["font_size"] <= 64
    assert all(len(line) <= 26 for line in layout["lines"])


def test_caption_style_is_large_readable_and_bottom_safe():
    style = caption_style_v2()
    assert style["font_size"] >= 28
    assert style["margin_v"] >= 210
    assert style["outline"] >= 3
    assert style["max_words_per_chunk"] <= 5


def test_very_long_headline_reduces_font_size_instead_of_overflowing():
    layout = fit_headline_layout("WHY OCEAN WATER CONTAINS SO MUCH DISSOLVED SALT")
    assert len(layout["lines"]) <= 2
    assert layout["font_size"] < 60
