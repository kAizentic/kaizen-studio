"""Logo Assets section end-to-end (004): grid + clear space + do/don'ts + bundle.

Derived variants are mechanically-safe only; the bundle labels measured vs
derived and the grid badges must agree. A one-logo kit still yields a valid
(thin) section.
"""

import json
import re
import zipfile
from pathlib import Path

from build_guide import build_guide

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _read(out):
    return (out / "index.html").read_text(encoding="utf-8")


def _logos_html(page: str) -> str:
    m = re.search(r'<section id="logo-assets">(.*?)</section>', page, re.S)
    assert m, "logo-assets section not found"
    return m.group(1)


def _manifest(out) -> list:
    with zipfile.ZipFile(out / "assets" / "brand-logos.zip") as z:
        return json.loads(z.read("manifest.json"))


def test_logo_section_grid_clearspace_donts_and_bundle(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    section = _logos_html(_read(out))

    # measured variants both present; single-color wordmark also derived white+black,
    # multicolor icon is refused (measured only)
    assert "wordmark" in section and "icon" in section
    assert "wordmark-white" in section and "wordmark-black" in section
    assert "icon-white" not in section and "icon-black" not in section

    # badges present for both measured and derived
    assert "Measured" in section and "Derived" in section

    # clear-space diagram + generic do/don'ts rendered with the real mark
    assert 'class="clearspace"' in section
    assert "Don't" in section or "Do not" in section
    assert "#0A2540" in section  # the actual mark is shown, not a placeholder

    # downloadable bundle
    assert 'href="assets/brand-logos.zip"' in section and "download" in section
    assert (out / "assets" / "brand-logos.zip").is_file()


def test_bundle_manifest_distinguishes_measured_vs_derived_and_matches_grid(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    section = _logos_html(_read(out))
    manifest = _manifest(out)

    sources = {e["source"] for e in manifest}
    assert sources == {"measured", "derived"}
    # filenames encode the provenance
    assert all(e["file"].startswith(("measured__", "derived__")) for e in manifest)

    # every derived entry is a monochrome of a single-color mark (safe transform)
    for e in manifest:
        if e["source"] == "derived":
            assert "monochrome" in e.get("derivation", "")

    # grid badge counts agree with the manifest
    assert section.count(">Measured<") == sum(e["source"] == "measured" for e in manifest)
    assert section.count(">Derived<") == sum(e["source"] == "derived" for e in manifest)


def test_donts_are_generic_not_brand_specific(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    section = _logos_html(_read(out))
    # generic best-practice rules — phrased about "the mark", no invented brand claims
    assert "clear space" in section.lower()
    assert "distort" in section.lower() or "stretch" in section.lower()


def test_one_logo_kit_degrades_to_thin_but_valid_section(tmp_path):
    out = build_guide(FIXTURES / "kit_one_logo.json", tmp_path / "guide")
    section = _logos_html(_read(out))

    assert "primary" in section
    assert "Measured" in section
    assert 'href="assets/brand-logos.zip"' in section
    # bundle exists and contains at least the one measured mark
    manifest = _manifest(out)
    assert any(e["source"] == "measured" for e in manifest)
