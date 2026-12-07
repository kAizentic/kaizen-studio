"""Normalize computed CTA-button styles into additive `visual.component_facts`.

Extraction-layer module (brand-guide ADR 0002): the Playwright tier records raw
computed styles from button-like elements; this picks the dominant opaque
button treatment (the brand CTA repeats across a page) and normalizes it into
kit facts. Pure — unit-testable from recorded candidates.
"""

from __future__ import annotations

import re
from collections import defaultdict

RGB_RE = re.compile(r"rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})(?:\s*,\s*([\d.]+))?", re.I)


def _to_hex(css_color: str) -> str | None:
    """rgb()/rgba() -> #hex; None for transparent or unparseable."""
    m = RGB_RE.search(css_color or "")
    if not m:
        return None
    r, g, b, a = m.groups()
    if a is not None and float(a) == 0:
        return None
    return "#{:02x}{:02x}{:02x}".format(int(r), int(g), int(b))


def normalize_component_facts(candidates: list[dict]) -> dict | None:
    groups: dict[str, list[dict]] = defaultdict(list)
    for c in candidates:
        bg = _to_hex(c.get("bg", ""))
        if bg is None or not c.get("area"):
            continue
        groups[bg].append(c)
    if not groups:
        return None

    bg, members = max(groups.items(), key=lambda kv: sum(m["area"] for m in kv[1]))
    lead = max(members, key=lambda m: m["area"])
    facts = {
        "bg": bg,
        "radius": lead.get("radius"),
        "padding": lead.get("padding"),
        "font_weight": lead.get("font_weight"),
        "source": "playwright",
        "confidence": "measured",
    }
    text = _to_hex(lead.get("color", ""))
    if text:
        facts["text_color"] = text
    shadow = lead.get("shadow")
    if shadow and shadow != "none":
        facts["shadow"] = shadow
    return {k: v for k, v in facts.items() if v is not None}
