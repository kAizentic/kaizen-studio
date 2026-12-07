"""Enrich a stock brand-teardown kit with the additive brand-guide fields.

Usage:
    python enrich_kit.py brand_kit.json            # in-place enrichment
    python enrich_kit.py brand_kit.json --fonts-dir fonts

Adds `visual.font_files[]` (license classification, free-face download,
served @font-face URLs for CDN-render) to a kit produced by the stock
brand-teardown extractor. Never re-runs the extraction cascade; never fails
the kit — errors land in `font_files_error`.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import requests

from component_facts import normalize_component_facts
from font_files import build_font_files, collect_font_face_urls
from logo_variants import normalize_logo_variants

REQUEST_TIMEOUT = 20
UA = "Mozilla/5.0 (compatible; brand-guide/1.0)"


def fetch_site_css(url: str) -> str:
    """Homepage HTML + all linked stylesheets, concatenated."""
    from urllib.parse import urljoin

    html = requests.get(url, headers={"User-Agent": UA}, timeout=REQUEST_TIMEOUT).text
    css_text = html
    for href in re.findall(r'<link[^>]+rel=["\']?stylesheet["\']?[^>]+href=["\']([^"\']+)', html, re.I):
        try:
            css_text += requests.get(urljoin(url, href), headers={"User-Agent": UA},
                                     timeout=REQUEST_TIMEOUT).text
        except Exception:  # noqa: BLE001
            continue
    return css_text


def enrich_fonts(kit: dict, fonts_dir, resolver=None, fetcher=None, css_fetcher=fetch_site_css) -> None:
    """Additive `font_files[]` enrichment; mutates the kit, never raises."""
    visual = kit.get("visual", kit)  # accept brand_kit.json or raw brand_visual.json
    typography = visual.get("typography")
    if not typography:
        return
    dest = Path(fonts_dir)
    dest.mkdir(parents=True, exist_ok=True)
    kwargs = {}
    if resolver:
        kwargs["resolver"] = resolver
    if fetcher:
        kwargs["fetcher"] = fetcher
    try:
        entries = build_font_files(typography, dest, **kwargs)
        for e in entries:
            for f in e.get("files", []):
                f["path"] = f"{dest.name}/{f['path']}"  # path relative to the kit file
        try:
            url = kit.get("target", {}).get("url", "")
            served = collect_font_face_urls(css_fetcher(url), base_url=url)
            for e in entries:
                if e["license"] == "commercial" and e["family"] in served:
                    e["css_urls"] = served[e["family"]]
        except Exception:  # noqa: BLE001 — css_urls are a best-effort extra
            pass
        visual["font_files"] = entries
    except Exception as e:  # noqa: BLE001
        kit["font_files_error"] = str(e)


def enrich_components(kit: dict, candidates: list[dict]) -> None:
    """Additive `visual.component_facts` from recorded CTA candidates; mutates the
    kit, never raises. Candidates are the computed button styles the Playwright
    tier records; a page with no findable CTA leaves the kit untouched (the guide
    falls back to default button geometry)."""
    visual = kit.get("visual", kit)
    try:
        facts = normalize_component_facts(candidates)
    except Exception:  # noqa: BLE001
        return
    if facts:
        visual["component_facts"] = facts


def enrich_logos(kit: dict, brandfetch_logos: list[dict]) -> None:
    """Additive `visual.logo_variants[]` from Brandfetch logo entries; mutates the
    kit, never raises. Records source-labeled URL variants; downloading the files
    (and setting a local `path`) is the runtime I/O edge, done separately."""
    visual = kit.get("visual", kit)
    try:
        variants = normalize_logo_variants(brandfetch_logos)
    except Exception:  # noqa: BLE001
        return
    if variants:
        visual["logo_variants"] = variants


def main() -> None:
    ap = argparse.ArgumentParser(description="Add additive brand-guide fields to a teardown kit.")
    ap.add_argument("kit", help="path to brand_kit.json / brand_visual.json (enriched in place)")
    ap.add_argument("--fonts-dir", default=None,
                    help="where to download free font files (default: fonts/ beside the kit)")
    args = ap.parse_args()

    kit_path = Path(args.kit).resolve()
    kit = json.loads(kit_path.read_text(encoding="utf-8"))
    fonts_dir = Path(args.fonts_dir) if args.fonts_dir else kit_path.parent / "fonts"
    enrich_fonts(kit, fonts_dir)
    kit_path.write_text(json.dumps(kit, indent=2, ensure_ascii=False), encoding="utf-8")
    n = len(kit.get("visual", kit).get("font_files", []))
    print(f"enriched {kit_path.name}: font_files entries: {n}")


if __name__ == "__main__":
    main()
