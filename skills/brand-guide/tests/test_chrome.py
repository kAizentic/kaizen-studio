"""Unit tests for the Guide Chrome derivation + WCAG contrast guardrail (pure functions)."""

import json

from chrome import WCAG_AA, contrast_ratio, derive_chrome


def _palette(kit_path):
    return json.loads(kit_path.read_text(encoding="utf-8"))["visual"]["palette"]


def test_contrast_ratio_black_on_white_is_21():
    assert round(contrast_ratio("#000000", "#FFFFFF"), 1) == 21.0
    assert round(contrast_ratio("#FFFFFF", "#000000"), 1) == 21.0  # symmetric


def test_brand_pure_chrome_uses_the_light_surface_not_the_primary_role(kit_full):
    # Stripe: #0A2540 is the frequency-ranked "primary" but it's a foreground/logo
    # navy — the actual surface is the near-white #F6F9FC. The guide must render
    # light-first, not invert the brand onto a dark background.
    chrome = derive_chrome(_palette(kit_full))
    assert chrome["fallback_used"] is False
    assert chrome["bg"] == "#F6F9FC"  # the light surface, from usage — not "primary"
    assert chrome["text"] == "#0A2540"  # dark navy reads on the light surface
    assert chrome["accent"] == "#533AFD"  # accent role honored
    assert contrast_ratio(chrome["bg"], chrome["text"]) >= WCAG_AA


def test_dark_first_brand_keeps_a_dark_surface():
    # a genuinely dark brand (no near-white in the palette) stays dark-first
    dark = [
        {"hex": "#0E0E10", "role": "primary"},
        {"hex": "#7C5CFF", "role": "accent"},
        {"hex": "#3A3A3D", "role": "secondary"},
    ]
    chrome = derive_chrome(dark)
    assert chrome["bg"] == "#0E0E10"
    assert contrast_ratio(chrome["bg"], chrome["text"]) >= WCAG_AA


def test_explicit_measured_background_role_overrides_inference():
    palette = [
        {"hex": "#0A2540", "role": "primary"},
        {"hex": "#FFFFFF", "role": "background"},  # measured page surface
        {"hex": "#635BFF", "role": "accent"},
    ]
    assert derive_chrome(palette)["bg"] == "#FFFFFF"


def test_garish_palette_triggers_fallback_and_stays_readable(kit_garish):
    chrome = derive_chrome(_palette(kit_garish))
    assert chrome["fallback_used"] is True
    assert contrast_ratio(chrome["bg"], chrome["text"]) >= WCAG_AA
    # fallback text is a derived neutral, not one of the unreadable palette values
    garish_hexes = {c["hex"].lower() for c in _palette(kit_garish)}
    assert chrome["text"].lower() not in garish_hexes


def test_empty_palette_still_yields_readable_chrome():
    chrome = derive_chrome([])
    assert chrome["fallback_used"] is True
    assert contrast_ratio(chrome["bg"], chrome["text"]) >= WCAG_AA
