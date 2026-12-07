"""Unit tests for extraction/component_facts normalization (offline, recorded candidates)."""

from component_facts import normalize_component_facts

# The shape the CTA-collection Playwright pass records per candidate.
RECORDED = [
    {"bg": "rgb(99, 91, 255)", "color": "rgb(255, 255, 255)", "radius": "6px",
     "padding": "10px 18px", "shadow": "rgba(0, 0, 0, 0.2) 0px 1px 2px 0px",
     "font_weight": "600", "area": 4200.0},
    {"bg": "rgb(99, 91, 255)", "color": "rgb(255, 255, 255)", "radius": "6px",
     "padding": "10px 18px", "shadow": "none", "font_weight": "600", "area": 3800.0},
    {"bg": "rgba(0, 0, 0, 0)", "color": "rgb(10, 37, 64)", "radius": "0px",
     "padding": "0px", "shadow": "none", "font_weight": "400", "area": 9000.0},
    {"bg": "rgb(230, 230, 230)", "color": "rgb(10, 37, 64)", "radius": "4px",
     "padding": "8px 12px", "shadow": "none", "font_weight": "400", "area": 900.0},
]


def test_dominant_opaque_cta_group_wins():
    facts = normalize_component_facts(RECORDED)
    assert facts["bg"] == "#635bff"
    assert facts["text_color"] == "#ffffff"
    assert facts["radius"] == "6px"
    assert facts["padding"] == "10px 18px"
    assert facts["font_weight"] == "600"
    assert facts["source"] == "playwright"
    assert facts["confidence"] == "measured"


def test_transparent_only_candidates_yield_none():
    transparent = [c for c in RECORDED if c["bg"].startswith("rgba(0, 0, 0, 0)")]
    assert normalize_component_facts(transparent) is None
    assert normalize_component_facts([]) is None


def test_enrich_writes_component_facts_from_recorded_cta():
    from enrich_kit import enrich_components

    kit = {"visual": {"palette": []}}
    enrich_components(kit, RECORDED)
    facts = kit["visual"]["component_facts"]
    assert facts["bg"] == "#635bff"
    assert facts["radius"] == "6px"
    assert facts["confidence"] == "measured"


def test_enrich_with_no_findable_cta_leaves_facts_absent():
    from enrich_kit import enrich_components

    kit = {"visual": {"palette": []}}
    enrich_components(kit, [])  # no CTA on the page
    assert "component_facts" not in kit["visual"]  # guide falls back to defaults
