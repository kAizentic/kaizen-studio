"""Design Principles (derived, badged) + optional flag-gated Voice section (005).

Honesty rules (teardown): pillars are only ever synthesized from measured
palette-role facts or evidenced tone descriptors, each carrying a visible
derived/inferred badge; tone is never fabricated. Voice is off by default.
"""

import json
import re
from pathlib import Path

from build_guide import build_guide

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _read(out):
    return (out / "index.html").read_text(encoding="utf-8")


def _principles_html(page: str) -> str:
    m = re.search(r'<section id="design-principles">(.*?)</section>', page, re.S)
    assert m, "design-principles section not found"
    return m.group(1)


def test_full_kit_yields_three_to_five_traceable_badged_pillars(kit_full, tmp_path):
    out = build_guide(kit_full, tmp_path / "guide")
    section = _principles_html(_read(out))

    pillars = re.findall(r'class="pillar"', section)
    assert 3 <= len(pillars) <= 5

    # each pillar shows its evidence (traceability) and a derived/inferred badge
    assert section.count('class="pillar-evidence"') == len(pillars)
    assert "Derived" in section  # palette-role facts
    assert "Inferred" in section  # evidenced tone descriptor ("precise")

    # traceable to real facts: the inferred light canvas and the evidenced tone
    assert "Light, open canvas" in section and "#F6F9FC" in section
    assert "precise" in section.lower()


def test_design_principles_numbered_03_after_typography(kit_full, tmp_path):
    page = _read(build_guide(kit_full, tmp_path / "guide"))
    assert ">02</span> Typography" in page
    assert ">03</span> Design Principles" in page
    assert page.index("Typography") < page.index("Design Principles") < page.index("Components")


def test_voice_is_off_by_default_and_needs_flag_plus_positioning(kit_full, tmp_path):
    # default: no Voice section even though kit_full has positioning data
    default_page = _read(build_guide(kit_full, tmp_path / "default"))
    assert "Voice &amp; Positioning" not in default_page and "voice-valueprop" not in default_page

    # flagged + positioning present: Voice renders with the value prop
    flagged_page = _read(build_guide(kit_full, tmp_path / "flagged", include_voice=True))
    assert "Voice &amp; Positioning" in flagged_page
    assert "Financial infrastructure for the internet" in flagged_page


def test_no_positioning_kit_is_palette_only_and_never_voices(kit_sparse, tmp_path):
    # kit_sparse has palette but no positioning block
    section = _principles_html(_read(build_guide(kit_sparse, tmp_path / "guide")))
    assert "Derived" in section          # palette-role facts only
    assert "Inferred" not in section     # no fabricated tone
    assert "#1B1B1B" in section          # traceable to the measured dark primary

    # even with the flag on, no positioning data => no Voice section
    flagged = _read(build_guide(kit_sparse, tmp_path / "flagged", include_voice=True))
    assert "Voice &amp; Positioning" not in flagged


def test_section_numbering_stays_coherent_when_principles_absent(tmp_path):
    # palette with only a neutral role + no positioning => no pillar is supported,
    # so Design Principles is omitted and Components takes 03 with no gap.
    kit = {
        "target": {"domain": "noprinciples.example"},
        "visual": {"palette": [{"hex": "#777777", "role": "neutral", "source": "static_css"}]},
    }
    kit_path = tmp_path / "kit.json"
    kit_path.write_text(json.dumps(kit), encoding="utf-8")
    page = _read(build_guide(kit_path, tmp_path / "guide"))

    assert "Design Principles" not in page
    assert ">01</span> Color System" in page
    assert ">02</span> Components" in page  # no skipped number
