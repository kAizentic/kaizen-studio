import os
import sys
from pathlib import Path

import pytest

SKILL_ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / "fixtures"

sys.path.insert(0, str(SKILL_ROOT / "scripts"))
sys.path.insert(0, str(SKILL_ROOT / "scripts" / "extraction"))


def pytest_collection_modifyitems(config, items):
    """Belt-and-suspenders for the live e2e: even if someone selects `-m e2e`,
    skip it unless BRAND_GUIDE_E2E is set, so no test ever hits the network by
    accident."""
    if os.environ.get("BRAND_GUIDE_E2E"):
        return
    skip = pytest.mark.skip(reason="live e2e disabled: set BRAND_GUIDE_E2E=1 (needs network + Playwright)")
    for item in items:
        if "e2e" in item.keywords:
            item.add_marker(skip)


@pytest.fixture
def kit_full() -> Path:
    return FIXTURES / "kit_full.json"


@pytest.fixture
def kit_sparse() -> Path:
    return FIXTURES / "kit_sparse.json"


@pytest.fixture
def kit_garish() -> Path:
    return FIXTURES / "kit_garish.json"
