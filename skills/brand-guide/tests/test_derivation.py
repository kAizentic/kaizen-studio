"""Logo derivation units (004): mechanically-safe transforms only.

Only monochrome recolor of effectively-single-color SVGs and clear-space
geometry are derived. Multicolor marks are refused (never recolored), because
recoloring them would corrupt the brand. Pure, offline-testable.
"""

from derivation import (
    clear_space,
    derive_monochrome,
    is_single_color,
    recolor_svg,
    svg_bbox,
)

SINGLE = '<svg viewBox="0 0 100 40"><path fill="#0A2540" d="M0 0h10v10H0z"/></svg>'
MULTI = (
    '<svg viewBox="0 0 40 40">'
    '<rect fill="#635BFF" width="20" height="40"/>'
    '<circle fill="#0A2540" cx="30" cy="20" r="10"/></svg>'
)


def test_single_color_svg_recolors_to_white_and_black():
    assert is_single_color(SINGLE)
    variants = derive_monochrome(SINGLE)
    suffixes = {suffix for suffix, _hex, _svg in variants}
    assert suffixes == {"white", "black"}

    white = next(svg for suffix, _h, svg in variants if suffix == "white")
    assert 'fill="#ffffff"' in white
    assert "#0A2540" not in white  # original brand color fully replaced


def test_multicolor_svg_is_refused():
    assert not is_single_color(MULTI)
    assert derive_monochrome(MULTI) == []  # no derived variant emitted


def test_recolor_preserves_none_and_geometry():
    svg = '<svg viewBox="0 0 10 10"><path fill="#123456" stroke="none" d="M1 1L9 9"/></svg>'
    out = recolor_svg(svg, "#000000")
    assert 'fill="#000000"' in out
    assert 'stroke="none"' in out          # none is left alone
    assert 'd="M1 1L9 9"' in out           # path geometry untouched


def test_clear_space_geometry_for_known_bounding_box():
    assert svg_bbox(SINGLE) == (100.0, 40.0)
    cs = clear_space(100.0, 40.0)          # standard rule: pad = half the mark height
    assert cs["pad"] == 20.0
    assert cs["canvas_w"] == 140.0 and cs["canvas_h"] == 80.0
