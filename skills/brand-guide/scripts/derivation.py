"""Logo assets: mechanically-safe derivation, clear-space, bundle, section (004).

Derivation is deliberately narrow (ADR 0002 — derivation must never damage the
brand): only monochrome recolor of effectively-single-color SVGs, a clear-space
diagram from the mark's bounding box, and (best-effort, when a rasterizer is
installed) SVG->PNG. Multicolor marks, raster recoloring, and background removal
are refused. Everything else degrades gracefully to "package what exists".
"""

from __future__ import annotations

import html as _html
import json
import re
import zipfile
from pathlib import Path

# --- pure SVG color analysis + recolor --------------------------------------

_COLOR = r"#[0-9a-fA-F]{3,8}|rgb\([^)]*\)|[a-zA-Z]+"
_COLOR_RE = re.compile(rf'(fill|stroke)(\s*[:=]\s*)(["\']?)({_COLOR})', re.I)
_IGNORE = {"none", "transparent", "currentcolor", "inherit"}


def svg_colors(svg: str) -> set[str]:
    """Distinct paint colors on fill/stroke, ignoring none/currentColor."""
    out = set()
    for m in _COLOR_RE.finditer(svg):
        val = m.group(4).strip().lower()
        if val not in _IGNORE:
            out.add(val)
    return out


def is_single_color(svg: str) -> bool:
    """Effectively single-color: at most one distinct paint color."""
    return len(svg_colors(svg)) <= 1


def recolor_svg(svg: str, target: str) -> str:
    """Repaint every explicit fill/stroke to `target`; leave none/currentColor
    and all geometry untouched. Only mechanically safe on single-color marks."""

    def repl(m: re.Match) -> str:
        if m.group(4).strip().lower() in _IGNORE:
            return m.group(0)
        return f"{m.group(1)}{m.group(2)}{m.group(3)}{target}"

    return _COLOR_RE.sub(repl, svg)


MONO = [("white", "#ffffff"), ("black", "#000000")]


def derive_monochrome(svg: str) -> list[tuple[str, str, str]]:
    """(suffix, hex, svg) for white + black — but only for a single-color mark.
    Multicolor marks are refused (empty list): recoloring them would corrupt the
    brand."""
    if not is_single_color(svg):
        return []
    return [(suffix, hex_, recolor_svg(svg, hex_)) for suffix, hex_ in MONO]


# --- clear space -------------------------------------------------------------

_VIEWBOX_RE = re.compile(r'viewBox\s*=\s*["\']\s*[\d.]+\s+[\d.]+\s+([\d.]+)\s+([\d.]+)', re.I)
_DIM_RE = re.compile(r'\b(width|height)\s*=\s*["\']?([\d.]+)', re.I)


def svg_bbox(svg: str) -> tuple[float, float]:
    """(width, height) from viewBox, falling back to width/height attrs, then 100x100."""
    m = _VIEWBOX_RE.search(svg)
    if m:
        return float(m.group(1)), float(m.group(2))
    dims = {k.lower(): float(v) for k, v in _DIM_RE.findall(svg)}
    return dims.get("width", 100.0), dims.get("height", 100.0)


CLEAR_SPACE_RATIO = 0.5  # padding = half the mark height on every side


def clear_space(mark_w: float, mark_h: float, ratio: float = CLEAR_SPACE_RATIO) -> dict:
    pad = round(mark_h * ratio, 2)
    return {
        "pad": pad,
        "mark_w": mark_w,
        "mark_h": mark_h,
        "canvas_w": mark_w + 2 * pad,
        "canvas_h": mark_h + 2 * pad,
    }


def clear_space_svg(cs: dict) -> str:
    """A small diagram: the clear-space canvas with the mark's area inset by pad."""
    return (
        f'<svg class="clearspace" viewBox="0 0 {cs["canvas_w"]} {cs["canvas_h"]}" '
        f'width="220" role="img" aria-label="clear space diagram">'
        f'<rect x="0" y="0" width="{cs["canvas_w"]}" height="{cs["canvas_h"]}" '
        'fill="none" stroke="var(--brand-muted)" stroke-dasharray="4 3"/>'
        f'<rect x="{cs["pad"]}" y="{cs["pad"]}" width="{cs["mark_w"]}" height="{cs["mark_h"]}" '
        'fill="var(--brand-accent)" opacity="0.15" stroke="var(--brand-accent)"/>'
        "</svg>"
    )


# --- planning: what to package + derive --------------------------------------

def has_logo_variants(kit: dict) -> bool:
    return bool(kit.get("visual", {}).get("logo_variants"))


def plan_logos(kit: dict, kit_path) -> dict:
    """Assemble the variant plan: every measured variant (from the kit), plus the
    mechanically-safe derived ones (monochrome of single-color SVGs). Reads local
    SVG content so it can inline the real mark and derive from it."""
    kit_dir = Path(kit_path).parent
    variants: list[dict] = []
    for entry in kit["visual"]["logo_variants"]:
        name = entry.get("label", "logo")
        fmt = entry.get("format")
        path = entry.get("path")
        content = None
        if path and (kit_dir / path).is_file() and fmt == "svg":
            content = (kit_dir / path).read_text(encoding="utf-8")
        variants.append({
            "label": name, "source": "measured", "format": fmt,
            "filename": f"{name}.{fmt}" if fmt else name, "content": content,
        })
        if content:  # derive only from a real single-color SVG; multicolor refused
            for suffix, _hex, svg in derive_monochrome(content):
                variants.append({
                    "label": f"{name}-{suffix}", "source": "derived", "format": "svg",
                    "filename": f"{name}--{suffix}.svg", "content": svg,
                    "derivation": f"monochrome {suffix}",
                })

    primary = next((v for v in variants
                    if v["source"] == "measured" and v["format"] == "svg" and v["content"]), None)
    clear = None
    if primary:
        w, h = svg_bbox(primary["content"])
        clear = clear_space(w, h)
        clear["svg"] = clear_space_svg(clear)
    return {"variants": variants, "clear_space": clear, "primary": primary,
            "bundle_href": "assets/brand-logos.zip"}


# --- rendering ---------------------------------------------------------------

_BADGE = {"measured": "badge-free", "derived": "badge-commercial"}

# Generic best-practice usage rules — never brand-specific, never invented claims.
DONTS = [
    "Keep the clear space around the mark — don't crowd it.",
    "Use the provided color variants — don't recolor the mark yourself.",
    "Don't stretch, distort, or rotate the mark.",
    "Don't place the mark on a low-contrast or busy background.",
]


def _variant_cell(v: dict) -> str:
    badge = v["source"].capitalize()
    badge_cls = _BADGE.get(v["source"], "badge-commercial")
    dark = v["label"].endswith("-white")  # white marks need a dark backing to be visible
    preview = v["content"] if (v["format"] == "svg" and v["content"]) else (
        f'<img src="assets/logos/{v["filename"]}" alt="{_html.escape(v["label"])}">')
    return (
        f'      <figure class="logo-cell{" on-dark" if dark else ""}">\n'
        f"        <div class=\"logo-preview\">{preview}</div>\n"
        f'        <figcaption>{_html.escape(v["label"])} '
        f'<span class="badge {badge_cls}">{badge}</span></figcaption>\n'
        "      </figure>"
    )


def render_logos(plan: dict) -> str:
    grid = "\n".join(_variant_cell(v) for v in plan["variants"])
    parts = [f'    <div class="logo-grid">\n{grid}\n    </div>']

    if plan.get("clear_space"):
        cs = plan["clear_space"]
        parts.append(
            '    <div class="clearspace-block">\n'
            f"      {cs['svg']}\n"
            f'      <p class="clearspace-note">Clear space: keep at least {cs["pad"]} units '
            "(half the mark height) free on every side.</p>\n"
            "    </div>"
        )

    donts = "".join(f"<li>{_html.escape(d, quote=False)}</li>" for d in DONTS)
    do_mark = ""
    if plan.get("primary") and plan["primary"]["content"]:
        do_mark = f'    <div class="logo-do">{plan["primary"]["content"]}</div>\n'
    parts.append(f'    <div class="logo-usage">\n{do_mark}      <ul class="donts">{donts}</ul>\n    </div>')

    parts.append(
        f'    <p><a class="logo-bundle" href="{plan["bundle_href"]}" download>'
        "Download all logo assets (.zip)</a></p>"
    )
    return "\n".join(parts)


# --- bundling ----------------------------------------------------------------

def write_logo_assets(plan: dict, assets_out) -> None:
    """Write measured + derived files into assets/logos and pack a zip whose
    filenames and manifest distinguish measured from derived."""
    assets_out = Path(assets_out)
    logos_dir = assets_out / "logos"
    manifest = []
    with zipfile.ZipFile(assets_out / "brand-logos.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for v in plan["variants"]:
            if v["content"] is None:  # non-svg with no local content — skip file ops
                continue
            logos_dir.mkdir(parents=True, exist_ok=True)
            (logos_dir / v["filename"]).write_text(v["content"], encoding="utf-8")
            arc = f'{v["source"]}__{v["filename"]}'
            z.writestr(arc, v["content"])
            entry = {"file": arc, "label": v["label"], "source": v["source"], "format": v["format"]}
            if v.get("derivation"):
                entry["derivation"] = v["derivation"]
            manifest.append(entry)
        z.writestr("manifest.json", json.dumps(manifest, indent=2))

