"""Producer side of 004: normalize Brandfetch logos into visual.logo_variants[]."""

from logo_variants import normalize_logo_variants

BRANDFETCH = [
    {"type": "logo", "theme": "dark", "formats": [{"src": "https://x/logo-dark.svg", "format": "svg"}]},
    {"type": "logo", "theme": "light", "formats": [{"src": "https://x/logo-light.svg", "format": "svg"}]},
    {"type": "icon", "theme": "dark", "formats": [{"src": "https://x/icon.png", "format": "png"}]},
]


def test_normalizes_brandfetch_logos_source_labeled():
    variants = normalize_logo_variants(BRANDFETCH)
    assert len(variants) == 3
    labels = {v["label"] for v in variants}
    assert {"logo-dark", "logo-light", "icon-dark"} <= labels
    assert all(v["source"] == "brandfetch" for v in variants)
    assert all(v.get("url") for v in variants)


def test_single_logo_kit_still_works():
    variants = normalize_logo_variants([BRANDFETCH[0]])
    assert len(variants) == 1
    assert variants[0]["format"] == "svg"


def test_no_logos_yields_empty_not_error():
    assert normalize_logo_variants([]) == []


def test_enrich_writes_logo_variants_and_single_logo_still_works():
    from enrich_kit import enrich_logos

    kit = {"visual": {"palette": []}}
    enrich_logos(kit, BRANDFETCH)
    assert len(kit["visual"]["logo_variants"]) == 3

    one = {"visual": {"palette": []}}
    enrich_logos(one, [BRANDFETCH[0]])
    assert len(one["visual"]["logo_variants"]) == 1

    none = {"visual": {"palette": []}}
    enrich_logos(none, [])  # no logos on the page
    assert "logo_variants" not in none["visual"]
