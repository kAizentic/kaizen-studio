"""Unit tests for extraction/font_files: license classification + font file capture.

All tests are offline — network access is injected (resolver/fetcher fakes).
"""

import enrich_kit
from font_files import build_font_files, classify_license, collect_font_face_urls


def fake_resolver(known=("Inter", "Roboto")):
    return lambda family: family in known


def test_google_resolvable_family_is_free_bundled():
    assert classify_license("Inter", resolver=fake_resolver()) == "free-bundled"


def test_unresolvable_family_is_commercial():
    assert classify_license("Soehne", resolver=fake_resolver()) == "commercial"


def test_unknown_is_treated_as_commercial_when_resolver_fails():
    def broken(_family):
        raise OSError("offline")

    assert classify_license("Inter", resolver=broken) == "commercial"


def test_build_font_files_bundles_free_and_links_commercial(tmp_path):
    typography = [
        {"family": "Inter", "usage": "heading"},
        {"family": "Inter", "usage": "body"},
        {"family": "Söhne", "usage": "display"},
    ]

    def fake_fetcher(family, dest):
        f = dest / f"{family.lower()}-400.woff2"
        f.write_bytes(b"stub")
        return [{"path": f.name, "format": "woff2", "weight": 400}]

    entries = build_font_files(typography, tmp_path, resolver=fake_resolver(), fetcher=fake_fetcher)

    assert [e["family"] for e in entries] == ["Inter", "Söhne"]  # deduped, order kept

    inter = entries[0]
    assert inter["license"] == "free-bundled"
    assert inter["usages"] == ["heading", "body"]
    assert (tmp_path / inter["files"][0]["path"]).is_file()

    soehne = entries[1]
    assert soehne["license"] == "commercial"
    assert "files" not in soehne  # never bundle commercial faces
    assert soehne["foundry_url"].startswith("https://")  # known foundry lookup


def test_commercial_without_known_foundry_omits_url_rather_than_inventing(tmp_path):
    entries = build_font_files(
        [{"family": "MysteryGrotesk", "usage": "body"}],
        tmp_path,
        resolver=fake_resolver(),
        fetcher=lambda family, dest: [],
    )
    assert entries[0]["license"] == "commercial"
    assert "foundry_url" not in entries[0]


def test_collect_font_face_urls_maps_served_webfonts_to_families():
    css = """
    @font-face { font-family: "Söhne"; src: url(https://cdn.example.com/soehne.woff2) format("woff2"); }
    @font-face { font-family: 'Inter'; src: url('/fonts/inter.woff2'); }
    body { font-family: Söhne, sans-serif; }
    """
    urls = collect_font_face_urls(css, base_url="https://example.com")
    assert urls["Söhne"] == ["https://cdn.example.com/soehne.woff2"]
    assert urls["Inter"] == ["https://example.com/fonts/inter.woff2"]


def test_enrich_fonts_prefixes_kit_relative_paths_and_survives_css_failure(tmp_path):
    def fake_fetcher(family, dest):
        f = dest / "inter.woff2"
        f.write_bytes(b"stub")
        return [{"path": f.name, "format": "woff2", "weight": 400}]

    def no_network(_url):
        raise OSError("offline")

    kit = {
        "target": {"domain": "x.example", "url": "https://x.example"},
        "visual": {"typography": [{"family": "Inter", "usage": "body"}]},
    }
    enrich_kit.enrich_fonts(
        kit, tmp_path / "fonts",
        resolver=fake_resolver(), fetcher=fake_fetcher, css_fetcher=no_network,
    )

    entry = kit["visual"]["font_files"][0]
    assert entry["files"][0]["path"] == "fonts/inter.woff2"
    assert "font_files_error" not in kit  # css_urls failure is non-fatal
