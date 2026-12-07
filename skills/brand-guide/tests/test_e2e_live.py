"""Live end-to-end (006): stripe.com -> extraction cascade -> Brand Kit -> guide.

Networked + Playwright. Never runs in the default suite: it is marked `e2e`
(deselected by `addopts = -m "not e2e"`) and additionally skipped unless
BRAND_GUIDE_E2E is set. Netlify deploy is intentionally NOT exercised here
(outward-facing, approval-gated — issue 007). Run with:

    BRAND_GUIDE_E2E=1 pytest -m e2e
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from build_guide import build_guide

pytestmark = pytest.mark.e2e

# The extraction cascade lives in the brand-teardown skill (ADR 0002).
TEARDOWN_CLI = Path.home() / ".claude" / "skills" / "brand-teardown" / "scripts" / "extract_brand.py"


def _run_guide_for_stripe(tmp_path: Path, env: dict) -> Path:
    if not TEARDOWN_CLI.is_file():
        pytest.skip(f"brand-teardown extractor not found at {TEARDOWN_CLI}")

    visual_path = tmp_path / "brand_visual.json"
    proc = subprocess.run(
        [sys.executable, str(TEARDOWN_CLI), "stripe.com", "--out", str(visual_path)],
        capture_output=True, text=True, env=env, timeout=240,
    )
    assert proc.returncode == 0, f"extraction cascade failed:\n{proc.stderr}"

    visual = json.loads(visual_path.read_text(encoding="utf-8"))
    assert visual.get("palette"), "cascade returned an empty palette"

    kit = {"target": {"domain": "stripe.com", "url": "https://stripe.com"}, "visual": visual}
    kit_path = tmp_path / "brand_kit.json"
    kit_path.write_text(json.dumps(kit), encoding="utf-8")
    return build_guide(kit_path, tmp_path / "guide")


def _assert_structural_integrity(out: Path) -> None:
    page = (out / "index.html").read_text(encoding="utf-8")
    assert (out / "assets" / "guide.css").is_file()
    assert "Color System" in page  # a real brand always yields at least a palette

    nums = [int(n) for n in re.findall(r'section-no">(\d+)<', page)]
    assert nums == list(range(1, len(nums) + 1)), f"non-contiguous section numbering: {nums}"
    assert len(nums) >= 2, "expected more than just the color section for a real brand"

    # if the cascade produced components/logos, their artifacts must be coherent
    if "Logo Assets" in page:
        assert (out / "assets" / "brand-logos.zip").is_file()
    if "Components" in page:
        assert "atom-btn" in page and "atom-snippet" in page


@pytest.mark.parametrize("with_key", [True, False], ids=["with-brandfetch-key", "cascade-fallback"])
def test_stripe_live_teardown_to_guide(with_key, tmp_path):
    env = dict(os.environ)
    if not with_key:
        env.pop("BRANDFETCH_API_KEY", None)  # force the tier-2/3 cascade fallback
    out = _run_guide_for_stripe(tmp_path, env)
    _assert_structural_integrity(out)
