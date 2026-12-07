"""Typography section behavior: specimens, license badges, bundle-vs-link (ADR 0003)."""

from pathlib import Path

from build_guide import build_guide

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def test_free_face_is_documented_bundled_and_downloadable(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    html = (out / "index.html").read_text(encoding="utf-8")

    assert "Typography" in html
    assert "Inter" in html
    assert "Free — bundled" in html  # license badge
    assert 'href="assets/fonts/inter-400.woff2"' in html and "download" in html

    # real files shipped into the guide folder
    assert (out / "assets" / "fonts" / "inter-400.woff2").is_file()
    assert (out / "assets" / "fonts" / "inter-700.woff2").is_file()

    # specimens render in the actual face via local @font-face
    css = (out / "assets" / "guide.css").read_text(encoding="utf-8")
    assert "@font-face" in css and "assets/fonts/inter-400.woff2" not in css
    assert "url(fonts/inter-400.woff2)" in css.replace('"', "").replace("'", "")


def test_commercial_face_links_foundry_and_ships_no_files(tmp_path):
    kit = FIXTURES / "kit_commercial_font.json"
    out = build_guide(kit, tmp_path / "guide")
    html = (out / "index.html").read_text(encoding="utf-8")

    assert "Söhne" in html  # the real family is documented, never substituted
    assert "Commercial — link to foundry" in html
    assert 'href="https://klim.co.nz/retail-fonts/soehne/"' in html

    # never bundle a commercial face
    fonts_dir = out / "assets" / "fonts"
    assert not fonts_dir.exists() or not any(fonts_dir.iterdir())

    # CDN-render: specimen uses the site's own served webfont
    css = (out / "assets" / "guide.css").read_text(encoding="utf-8")
    assert "https://cdn.soehne-brand.example/soehne-buch.woff2" in css


def test_typography_section_is_numbered_after_color(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    html = (out / "index.html").read_text(encoding="utf-8")
    assert html.index("Color System") < html.index("Typography")
    assert ">02</span> Typography" in html
