"""Behavioral tests for the guide build: brand_kit.json in -> static guide folder out.

Tests exercise the public seam only (build_guide / the CLI); they assert on the
emitted artifacts, never on internals.
"""

import re
import subprocess
import sys
from pathlib import Path

from build_guide import build_guide
from chrome import contrast_ratio

BUILD_CLI = Path(__file__).resolve().parents[1] / "scripts" / "build_guide.py"


def _css_var(css: str, name: str) -> str:
    m = re.search(rf"{name}:\s*(#[0-9a-fA-F]{{6}})", css)
    assert m, f"{name} not found in emitted CSS"
    return m.group(1)


def test_build_emits_guide_with_color_system_section(kit_full, tmp_path):
    out = tmp_path / "guide"
    build_guide(kit_full, out)

    index = out / "index.html"
    assert index.is_file()
    html = index.read_text(encoding="utf-8")
    assert "Color System" in html


def test_color_section_lists_every_palette_entry_with_hex_rgb_and_role(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    html = (out / "index.html").read_text(encoding="utf-8")

    # every fixture palette entry: hex, rgb() equivalent, and role label
    assert "#0A2540" in html and "rgb(10, 37, 64)" in html and "primary" in html
    assert "#533AFD" in html and "rgb(83, 58, 253)" in html and "accent" in html
    assert "#F6F9FC" in html and "rgb(246, 249, 252)" in html and "neutral" in html
    assert "#425466" in html and "rgb(66, 84, 102)" in html and "secondary" in html


def test_swatches_are_click_to_copy_via_shipped_vanilla_js(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    html = (out / "index.html").read_text(encoding="utf-8")

    # copy affordance on every swatch, wired to a locally shipped script
    assert html.count('data-copy="#') == 4
    assert 'src="assets/guide.js"' in html

    js = (out / "assets" / "guide.js").read_text(encoding="utf-8")
    assert "navigator.clipboard" in js
    assert "data-copy" in js


def test_guide_chrome_uses_kit_tokens_with_readable_pairing(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    html = (out / "index.html").read_text(encoding="utf-8")
    assert 'href="assets/guide.css"' in html

    css = (out / "assets" / "guide.css").read_text(encoding="utf-8")
    bg = _css_var(css, "--brand-bg")
    text = _css_var(css, "--brand-text")
    accent = _css_var(css, "--brand-accent")

    # chrome reflects how the brand uses color: the light surface as bg (not the
    # frequency-ranked "primary" navy), accent role honored, readable pairing
    assert bg == "#F6F9FC"
    assert accent == "#533AFD"
    assert contrast_ratio(bg, text) >= 4.5


def test_sections_are_numbered_by_presence(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    html = (out / "index.html").read_text(encoding="utf-8")
    assert "01" in html and "Color System" in html


def test_sparse_palette_only_kit_builds_a_valid_thin_guide(kit_sparse, tmp_path):
    out = build_guide(kit_sparse, tmp_path / "guide")
    html = (out / "index.html").read_text(encoding="utf-8")

    assert "Color System" in html
    assert html.count('data-copy="#') == 2  # exactly the two measured colors, nothing invented


def test_kit_without_palette_omits_color_section_and_fabricates_nothing(tmp_path):
    kit = tmp_path / "kit.json"
    kit.write_text(
        '{"target": {"domain": "no-visuals.example", "url": "https://no-visuals.example"}}',
        encoding="utf-8",
    )
    out = build_guide(kit, tmp_path / "guide")
    html = (out / "index.html").read_text(encoding="utf-8")

    assert "Color System" not in html  # section omitted, not rendered empty
    assert "data-copy" not in html  # no invented swatches
    assert "no-visuals.example" in html  # page itself still valid
    assert (out / "assets" / "guide.css").is_file()  # chrome falls back, still ships


def test_garish_kit_ships_with_guardrailed_readable_chrome(kit_garish, tmp_path):
    out = build_guide(kit_garish, tmp_path / "guide")
    css = (out / "assets" / "guide.css").read_text(encoding="utf-8")
    bg = _css_var(css, "--brand-bg")
    text = _css_var(css, "--brand-text")
    assert contrast_ratio(bg, text) >= 4.5


# W3C XML namespace URIs (SVG, xlink, …) are declarations, not network fetches.
_NAMESPACE_URIS = "http://www.w3.org/"
_BINARY_SUFFIXES = {".zip", ".woff2", ".woff", ".png", ".jpg", ".ico"}


def test_emitted_guide_is_fully_self_contained(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    for f in out.rglob("*"):
        if not f.is_file() or f.suffix.lower() in _BINARY_SUFFIXES:
            continue
        content = f.read_text(encoding="utf-8").replace(_NAMESPACE_URIS, "")
        assert "http://" not in content and "https://" not in content, (
            f"{f.name} references the network"
        )


def test_cli_builds_guide_folder(kit_full, tmp_path):
    out = tmp_path / "cli-guide"
    result = subprocess.run(
        [sys.executable, str(BUILD_CLI), str(kit_full), "-o", str(out)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert (out / "index.html").is_file()
    assert (out / "assets" / "guide.css").is_file()
    assert (out / "assets" / "guide.js").is_file()
