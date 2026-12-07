"""Build a self-contained static brand guide folder from a brand_kit.json.

Public seam: build_guide(kit_path, out_dir) and the CLI wrapper.
Guide = one linear HTML page + assets; plain HTML/CSS/vanilla JS, no server,
no build step (ADR 0004). Sections render only when their kit data exists.
"""

from __future__ import annotations

import html
import json
import shutil
from pathlib import Path

import atoms
import derivation
import principles
from chrome import derive_chrome, rgb_css

ASSETS_SRC = Path(__file__).resolve().parent / "assets"


def _has_palette(kit: dict) -> bool:
    return bool(kit.get("visual", {}).get("palette"))


def _render_color_section(kit: dict) -> str:
    palette = kit["visual"]["palette"]
    return "\n".join(
        f'      <button class="swatch" type="button" data-copy="{c["hex"]}" '
        f'title="Copy {c["hex"]}"><span class="chip" style="background:{c["hex"]}"></span>'
        f'{c["hex"]} · {rgb_css(c["hex"])} — {c.get("role", "")}</button>'
        for c in palette
    )


SPECIMEN = "The quick brown fox jumps over the lazy dog — 0123456789"

FREE_BADGE = "Free — bundled"
COMMERCIAL_BADGE = "Commercial — link to foundry"


def _font_entries(kit: dict) -> list[dict]:
    """font_files[] when the kit carries them; else conservative fallback from typography."""
    visual = kit.get("visual", {})
    if visual.get("font_files"):
        return visual["font_files"]
    entries: dict[str, dict] = {}
    for t in visual.get("typography", []):
        fam = t.get("family")
        if not fam:
            continue
        e = entries.setdefault(fam, {"family": fam, "license": "commercial", "usages": []})
        if t.get("usage") and t["usage"] not in e["usages"]:
            e["usages"].append(t["usage"])
    return list(entries.values())


def _has_typography(kit: dict) -> bool:
    return bool(_font_entries(kit))


def _render_typography_section(kit: dict) -> str:
    blocks = []
    for e in _font_entries(kit):
        family = e["family"]
        free = e.get("license") == "free-bundled"
        badge = FREE_BADGE if free else COMMERCIAL_BADGE
        badge_cls = "badge-free" if free else "badge-commercial"
        weights = " / ".join(str(w) for w in e.get("weights", [])) or "400"

        if free:
            links = " ".join(
                f'<a class="font-dl" download href="assets/fonts/{Path(f["path"]).name}">'
                f'{Path(f["path"]).name}</a>'
                for f in e.get("files", [])
            )
        elif e.get("foundry_url"):
            links = (
                f'<a class="font-foundry" href="{e["foundry_url"]}">Get the license from the '
                "foundry</a> <span class=\"license-note\">licensed face — not redistributed</span>"
            )
        else:
            links = '<span class="license-note">licensed face — obtain from its foundry</span>'

        blocks.append(
            '      <div class="font-family">\n'
            f'        <h3>{family} <span class="badge {badge_cls}">{badge}</span></h3>\n'
            f'        <p class="specimen" style="font-family: \'{family}\', system-ui, sans-serif">'
            f"{SPECIMEN}</p>\n"
            f'        <p class="font-meta">{", ".join(e.get("usages", []))} · weights {weights}</p>\n'
            f"        <p>{links}</p>\n"
            "      </div>"
        )
    return "\n".join(blocks)


# The section shell: (slug, title, has_data, render_body). A section renders only
# when its kit data exists; numbering is assigned by presence order. Future
# sections (components, logos, …) register here.
SECTIONS = [
    ("color-system", "Color System", _has_palette, _render_color_section),
    ("typography", "Typography", _has_typography, _render_typography_section),
    ("design-principles", "Design Principles", principles.has_principles, principles.render_principles),
    ("components", "Components", atoms.has_components, atoms.render_components),
]

# Voice & Positioning is off by default: appended only when the build flag is set
# AND the kit carries positioning data. Renders last.
VOICE_SECTION = ("voice", "Voice & Positioning", principles.has_positioning, principles.render_voice)


def _sections_for(include_voice: bool, logo_plan: dict | None = None) -> list:
    sections = list(SECTIONS)
    if logo_plan is not None:
        # logo-assets renders after Components, before Voice; body closes over the plan
        sections.append(
            ("logo-assets", "Logo Assets", lambda k: True, lambda k: derivation.render_logos(logo_plan))
        )
    if include_voice:
        sections.append(VOICE_SECTION)
    return sections


def _font_face_css(kit: dict) -> str:
    """@font-face blocks: local files for free faces, served CDN urls for commercial."""
    rules = []
    for e in _font_entries(kit):
        if e.get("license") == "free-bundled":
            for f in e.get("files", []):
                rules.append(
                    "@font-face {\n"
                    f"  font-family: '{e['family']}';\n"
                    f"  src: url(fonts/{Path(f['path']).name}) format('{f.get('format', 'woff2')}');\n"
                    f"  font-weight: {f.get('weight', 400)};\n"
                    "}"
                )
        else:
            for url in e.get("css_urls", []):
                rules.append(
                    "@font-face {\n"
                    f"  font-family: '{e['family']}';\n"
                    f"  src: url({url}) format('woff2');\n"
                    "}"
                )
    return "\n".join(rules)


def _copy_font_files(kit: dict, kit_path: Path, assets_out: Path) -> None:
    fonts_out = assets_out / "fonts"
    for e in _font_entries(kit):
        if e.get("license") != "free-bundled":
            continue
        for f in e.get("files", []):
            src = kit_path.parent / f["path"]
            if src.is_file():
                fonts_out.mkdir(parents=True, exist_ok=True)
                shutil.copy(src, fonts_out / src.name)


def _render_sections(kit: dict, sections: list) -> str:
    rendered = []
    number = 0
    for slug, title, has_data, render_body in sections:
        if not has_data(kit):
            continue
        number += 1
        rendered.append(
            f'  <section id="{slug}">\n'
            f'    <h2><span class="section-no">{number:02d}</span> {html.escape(title)}</h2>\n'
            f"{render_body(kit)}\n"
            "  </section>"
        )
    return "\n".join(rendered)


def build_guide(kit_path: Path | str, out_dir: Path | str, include_voice: bool = False) -> Path:
    kit_path = Path(kit_path)
    kit = json.loads(kit_path.read_text(encoding="utf-8"))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    logo_plan = derivation.plan_logos(kit, kit_path) if derivation.has_logo_variants(kit) else None
    sections = _sections_for(include_voice, logo_plan)

    domain = kit.get("target", {}).get("domain", "brand")
    chrome = derive_chrome(kit.get("visual", {}).get("palette", []))
    html = (
        "<!doctype html>\n<html lang=\"en\">\n<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{domain} — Brand Guide</title>\n"
        '<link rel="stylesheet" href="assets/guide.css">\n'
        "</head>\n<body>\n<main>\n"
        f"<h1>{domain} — Brand Guide</h1>\n"
        f"{_render_sections(kit, sections)}\n"
        "</main>\n"
        '<script src="assets/guide.js"></script>\n'
        "</body>\n</html>\n"
    )
    (out / "index.html").write_text(html, encoding="utf-8")

    assets_out = out / "assets"
    assets_out.mkdir(exist_ok=True)
    shutil.copy(ASSETS_SRC / "guide.js", assets_out / "guide.js")
    _copy_font_files(kit, kit_path, assets_out)
    if logo_plan is not None:
        derivation.write_logo_assets(logo_plan, assets_out)

    root_vars = [
        f"  --brand-{name}: {chrome[name]};" for name in ("bg", "text", "accent", "surface", "muted")
    ]
    body_family = next(
        (e["family"] for e in _font_entries(kit) if "body" in e.get("usages", [])),
        next((e["family"] for e in _font_entries(kit)), None),
    )
    if body_family:
        root_vars.append(f"  --brand-font: '{body_family}', system-ui, sans-serif;")
    css_parts = [":root {\n" + "\n".join(root_vars) + "\n}"]
    font_faces = _font_face_css(kit)
    if font_faces:
        css_parts.append(font_faces)
    if atoms.has_components(kit):
        css_parts.append(atoms.atoms_css(kit))
    css_parts.append((ASSETS_SRC / "base.css").read_text(encoding="utf-8"))
    (assets_out / "guide.css").write_text("\n\n".join(css_parts), encoding="utf-8")
    return out


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Build a self-contained static brand guide from a brand_kit.json."
    )
    parser.add_argument("kit", help="path to brand_kit.json (from brand-teardown)")
    parser.add_argument("-o", "--out", required=True, help="output folder for the guide")
    parser.add_argument("--include-voice", action="store_true",
                        help="include the Voice & Positioning section (off by default)")
    args = parser.parse_args()
    out = build_guide(args.kit, args.out, include_voice=args.include_voice)
    print(f"guide built: {out / 'index.html'}")


if __name__ == "__main__":
    main()
