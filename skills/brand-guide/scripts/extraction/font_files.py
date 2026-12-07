"""Font file capture for the extended brand kit (additive `visual.font_files[]`).

Extraction-layer module (ADR 0002): off-the-wire fact gathering — license
classification via Google Fonts resolvability, font file download for free
faces, and @font-face URL capture for site-served webfonts. Network access is
injected so it stays unit-testable.

Lives in the brand-guide repo (not brand-teardown) because the brand-teardown
skill directory is marketplace-managed and was re-synced/wiped mid-development
(2026-07-02); see the recovery note in the brand-guide-v1 board. It remains
extraction-layer code in spirit: it consumes stock teardown output and never
re-runs the extraction cascade.

License rule (ADR 0003): Google-Fonts-resolvable => "free-bundled" (OFL-class);
anything else — including lookup failure — => "commercial" (never bundle by default).
"""

from __future__ import annotations

import re

import requests

REQUEST_TIMEOUT = 20
UA = "Mozilla/5.0 (compatible; brand-guide/1.0)"

GOOGLE_CSS2 = "https://fonts.googleapis.com/css2?family={family}:wght@400"


def google_fonts_resolver(family: str) -> bool:
    resp = requests.get(
        GOOGLE_CSS2.format(family=family.replace(" ", "+")),
        headers={"User-Agent": UA},
        timeout=REQUEST_TIMEOUT,
    )
    return resp.status_code == 200


def classify_license(family: str, resolver=google_fonts_resolver) -> str:
    try:
        return "free-bundled" if resolver(family) else "commercial"
    except Exception:  # noqa: BLE001 — unknown/unreachable: never bundle
        return "commercial"


# Public foundry pages for common commercial faces. A lookup of public facts —
# families not listed simply get no foundry_url (omit, never invent).
FOUNDRY_URLS = {
    "söhne": "https://klim.co.nz/retail-fonts/soehne/",
    "helvetica neue": "https://www.linotype.com/1266/helvetica-family.html",
    "gt america": "https://www.grillitype.com/typeface/gt-america",
    "circular": "https://lineto.com/typefaces/circular",
    "graphik": "https://commercialtype.com/catalog/graphik",
}


def _css2_fetcher(family: str, dest_dir) -> list[dict]:
    """Download a free face's files from the Google Fonts css2 endpoint."""
    files = []
    css = requests.get(
        GOOGLE_CSS2.format(family=family.replace(" ", "+")),
        headers={"User-Agent": UA},
        timeout=REQUEST_TIMEOUT,
    ).text
    for url in dict.fromkeys(re.findall(r"url\((https://[^)]+\.(?:woff2|ttf))\)", css)):
        name = url.rsplit("/", 1)[-1]
        (dest_dir / name).write_bytes(
            requests.get(url, headers={"User-Agent": UA}, timeout=REQUEST_TIMEOUT).content
        )
        files.append({"path": name, "format": name.rsplit(".", 1)[-1], "weight": 400})
    return files


def build_font_files(typography: list[dict], dest_dir, resolver=google_fonts_resolver,
                     fetcher=_css2_fetcher) -> list[dict]:
    """Turn typography entries into additive `visual.font_files[]` kit entries."""
    families: dict[str, list[str]] = {}
    for t in typography:
        fam = t.get("family")
        if not fam:
            continue
        families.setdefault(fam, [])
        usage = t.get("usage")
        if usage and usage not in families[fam]:
            families[fam].append(usage)

    entries = []
    for family, usages in families.items():
        entry = {"family": family, "license": classify_license(family, resolver), "usages": usages}
        if entry["license"] == "free-bundled":
            files = fetcher(family, dest_dir)
            entry["files"] = files
            entry["weights"] = sorted({f.get("weight", 400) for f in files}) or [400]
        else:
            foundry = FOUNDRY_URLS.get(family.lower())
            if foundry:
                entry["foundry_url"] = foundry
        entries.append(entry)
    return entries


FONT_FACE_RE = re.compile(r"@font-face\s*\{([^}]*)\}", re.I | re.S)
FAMILY_DECL_RE = re.compile(r"font-family\s*:\s*[\"']?([^;\"'}]+)", re.I)
SRC_URL_RE = re.compile(r"url\(\s*[\"']?([^)\"']+\.woff2?)[\"']?\s*\)", re.I)


def collect_font_face_urls(css_text: str, base_url: str = "") -> dict[str, list[str]]:
    """Map family -> served webfont URLs from @font-face blocks (CDN-render facts)."""
    from urllib.parse import urljoin

    out: dict[str, list[str]] = {}
    for block in FONT_FACE_RE.finditer(css_text):
        body = block.group(1)
        fam_m = FAMILY_DECL_RE.search(body)
        if not fam_m:
            continue
        family = fam_m.group(1).strip()
        urls = [urljoin(base_url, u) for u in SRC_URL_RE.findall(body)]
        if urls:
            out.setdefault(family, []).extend(urls)
    return out
