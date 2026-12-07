"""Normalize Brandfetch logo entries into additive `visual.logo_variants[]`.

Extraction layer (brand-guide ADR 0002): flattens Brandfetch's logo/icon +
theme + formats into source-labeled variant records. Pure — no download here;
the enrich driver fetches the files. A single logo still yields a valid list.
"""

from __future__ import annotations


def normalize_logo_variants(brandfetch_logos: list[dict]) -> list[dict]:
    variants: list[dict] = []
    for logo in brandfetch_logos or []:
        kind = logo.get("type", "logo")
        theme = logo.get("theme")
        label = f"{kind}-{theme}" if theme else kind
        for fmt in logo.get("formats", []):
            src = fmt.get("src")
            if not src:
                continue
            variants.append({
                "label": label,
                "format": fmt.get("format"),
                "source": "brandfetch",
                "url": src,
            })
    return variants
