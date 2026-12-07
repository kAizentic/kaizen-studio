"""Graceful-degradation matrix (006): every sparse kit yields a valid, smaller
guide with nothing fabricated.

The core invariant is section ⟺ backing data — a section may appear only when the
kit carries the data behind it. If a future change made any section render
unconditionally, the matrix's exact-set assertion fails (a fabrication fails the
suite). Fully offline.
"""

import re
from pathlib import Path

import pytest

from build_guide import build_guide

FIXTURES = Path(__file__).resolve().parent / "fixtures"
_BINARY = {".zip", ".woff2", ".woff", ".png", ".jpg", ".ico"}


def _page(out) -> str:
    return (out / "index.html").read_text(encoding="utf-8")


def _sections(page: str) -> list[tuple[int, str]]:
    return [(int(n), t.strip())
            for n, t in re.findall(r'<span class="section-no">(\d+)</span> ([^<]+)</h2>', page)]


def _assert_valid_guide(out) -> None:
    assert (out / "index.html").is_file()
    assert (out / "assets" / "guide.css").is_file()
    # section numbers are 1..N, contiguous and in order (no gap when a section drops)
    nums = [n for n, _ in _sections(_page(out))]
    assert nums == list(range(1, len(nums) + 1)), f"non-contiguous numbering: {nums}"
    # self-contained: no remote resource refs (W3C namespace URIs / binaries excluded)
    for f in out.rglob("*"):
        if f.is_file() and f.suffix.lower() not in _BINARY:
            c = f.read_text(encoding="utf-8").replace("http://www.w3.org/", "")
            assert "http://" not in c and "https://" not in c, f"{f.name} references the network"


# fixture -> the exact set of sections it should render (Voice excluded; it is flag-gated)
MATRIX = [
    ("kit_full.json", {"Color System", "Typography", "Design Principles", "Components", "Logo Assets"}),
    ("kit_sparse.json", {"Color System", "Design Principles", "Components"}),
    ("kit_one_logo.json", {"Color System", "Design Principles", "Components", "Logo Assets"}),
    ("kit_no_fonts.json", {"Color System", "Design Principles", "Components", "Logo Assets"}),
    ("kit_no_component_facts.json", {"Color System", "Typography", "Design Principles", "Components"}),
    ("kit_neutral_only.json", {"Color System", "Components"}),
]


@pytest.mark.parametrize("fixture,expected", MATRIX, ids=[m[0] for m in MATRIX])
def test_sections_match_backing_data(fixture, expected, tmp_path):
    out = build_guide(FIXTURES / fixture, tmp_path / "g")
    _assert_valid_guide(out)
    titles = {t for _, t in _sections(_page(out))}
    titles.discard("Voice & Positioning")
    assert titles == expected


@pytest.mark.parametrize("fixture", [m[0] for m in MATRIX])
def test_voice_never_fabricated_across_matrix(fixture, tmp_path):
    # even with the flag forced on, Voice appears only where positioning data exists
    out = build_guide(FIXTURES / fixture, tmp_path / "g", include_voice=True)
    page = _page(out)
    import json
    kit = json.loads((FIXTURES / fixture).read_text(encoding="utf-8"))
    has_positioning = bool(kit.get("positioning"))
    assert ("Voice &amp; Positioning" in page) == has_positioning


def test_palette_only_fabricates_nothing(tmp_path):
    out = build_guide(FIXTURES / "kit_sparse.json", tmp_path / "g")
    page = _page(out)
    assert "specimen" not in page                       # no font specimens invented
    assert "Inferred" not in page                        # no fabricated tone pillars
    assert not (out / "assets" / "brand-logos.zip").exists()  # no logo bundle from nothing
    assert "logo-assets" not in page and "Typography" not in page


def test_no_component_facts_uses_defaults_not_invented_measurements(tmp_path):
    out = build_guide(FIXTURES / "kit_no_component_facts.json", tmp_path / "g")
    css = (out / "assets" / "guide.css").read_text(encoding="utf-8")
    assert "border-radius: 8px" in css        # default geometry
    assert "10px 18px" not in css             # not the measured facts from another kit
