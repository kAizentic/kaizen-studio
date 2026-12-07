"""Components section: data-driven button atoms + synthesized Revealed Code (003).

Revealed Code is always synthesized clean HTML/CSS with tokens as custom
properties, never scraped site code (ADR 0002). The rendered element and its
snippet come from one atom definition — no drift.
"""

import html as htmllib
import re
from pathlib import Path

import pytest

from build_guide import build_guide

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _read(out):
    return (out / "index.html").read_text(encoding="utf-8")


def test_components_section_renders_three_button_variants_from_defaults(kit_sparse, tmp_path):
    # kit_sparse carries palette only (no component_facts) — buttons must still
    # render from defaults + tokens.
    out = build_guide(kit_sparse, tmp_path / "guide")
    page = _read(out)

    assert "Components" in page
    for label in ("Primary", "Secondary", "Ghost"):
        assert label in page
    # three live button elements actually rendered (not just labels)
    assert len(re.findall(r'class="atom-btn atom-btn-\w+"', page)) == 3

    css = (out / "assets" / "guide.css").read_text(encoding="utf-8")
    assert "border-radius: 8px" in css  # default geometry when no facts


def _primary_snippet(page: str) -> str:
    """The unescaped Revealed Code for the primary button."""
    m = re.search(r'id="snip-button-primary"[^>]*><code>(.*?)</code></pre>', page, re.S)
    assert m, "primary button snippet not found"
    return htmllib.unescape(m.group(1))


def test_revealed_code_is_self_contained_tokened_and_framework_free(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    page = _read(out)
    snippet = _primary_snippet(page)

    # self-contained: declares its own token values, then uses them
    assert ":root" in snippet and "--brand-accent: #533AFD" in snippet
    assert "var(--brand-accent)" in snippet
    assert "<button" in snippet and "Get started" in snippet

    # measured geometry flows into the snippet (facts, not defaults)
    assert "padding: 10px 18px" in snippet
    assert "border-radius: 6px" in snippet

    # plain HTML/CSS — no framework artifacts
    for artifact in ("className", "import ", "<script", "jsx", "v-bind", "ng-"):
        assert artifact not in snippet

    # one-click copy present, carrying the snippet itself
    assert 'class="atom-copy"' in page and "data-copy=" in page


def test_live_button_and_snippet_share_one_definition(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    page = _read(out)
    css = (out / "assets" / "guide.css").read_text(encoding="utf-8")
    snippet = _primary_snippet(page)

    # colors, radius, padding are identical in the live stylesheet and the snippet
    for decl in ("background: var(--brand-accent)", "padding: 10px 18px", "border-radius: 6px"):
        assert decl in css, f"missing in live css: {decl}"
        assert decl in snippet, f"missing in snippet: {decl}"


def test_click_to_reveal_is_wired_offline_in_shipped_js(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    page = _read(out)

    # markup side: a reveal trigger targeting a hidden snippet by id
    assert 'data-reveal="snip-button-primary"' in page
    assert 'id="snip-button-primary"' in page and "hidden" in page

    # behavior side: vanilla JS toggles the target's hidden state; no network
    js = (out / "assets" / "guide.js").read_text(encoding="utf-8")
    assert "data-reveal" in js
    assert "hidden" in js
    for net in ("fetch(", "XMLHttpRequest", "import "):
        assert net not in js


def test_registry_is_data_driven_new_atom_needs_only_an_entry(kit_sparse, tmp_path, monkeypatch):
    import atoms

    badge = {
        "name": "Badge",
        "slug": "badge",
        "tag": "span",
        "sample": "New",
        "live_class": "atom-badge",
        "snippet_class": "badge",
        "tokens": ["accent"],
        "variants": [{"key": "solid", "label": "Solid"}],
        "style_fn": lambda key, facts: [("background", "var(--brand-accent)")],
    }
    # only add a data entry — no change to build_guide or the renderer
    monkeypatch.setattr(atoms, "ATOMS", atoms.ATOMS + [badge])

    out = build_guide(kit_sparse, tmp_path / "guide")
    page = _read(out)
    css = (out / "assets" / "guide.css").read_text(encoding="utf-8")

    # the new atom rendered a live element, a snippet, and a live CSS rule
    assert 'id="atom-badge"' in page
    assert 'class="atom-badge atom-badge-solid"' in page
    assert 'id="snip-badge-solid"' in page
    assert ".atom-badge-solid {" in css
