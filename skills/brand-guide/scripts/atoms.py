"""Data-driven atom registry + synthesized Revealed Code (issue 003).

One definition per atom (in ATOMS) drives BOTH the rendered element and its
Revealed Code snippet — a single source, so the two can never drift. Revealed
Code is always clean, self-contained, framework-free HTML/CSS with tokens as
CSS custom properties; it is synthesized from the definition, never scraped
site DOM (ADR 0002).

The build layer is generic over ATOMS: adding an atom is a new entry here, not
a change to the renderer. Geometry (radius/padding/weight/shadow) comes from the
kit's measured `visual.component_facts` when present, else conservative
defaults; colors always bind to brand tokens.
"""

from __future__ import annotations

import html as _html

from chrome import contrast_ratio, derive_chrome

BUTTON_DEFAULTS = {
    "radius": "8px",
    "padding": "0.6rem 1.1rem",
    "font_weight": "600",
}


def _geometry(facts: dict) -> list[tuple[str, str]]:
    f = {**BUTTON_DEFAULTS, **(facts or {})}
    decls = [
        ("padding", f["padding"]),
        ("border-radius", f["radius"]),
        ("font-weight", str(f["font_weight"])),
    ]
    shadow = (facts or {}).get("shadow")
    if shadow and shadow != "none":
        decls.append(("box-shadow", shadow))
    return decls


def _button_style(variant_key: str, facts: dict) -> list[tuple[str, str]]:
    """Ordered CSS declarations for a button variant: brand-token colors first,
    then measured-or-default geometry. Colors are token references so the button
    demonstrates the brand's own system."""
    colors = {
        "primary": [
            ("background", "var(--brand-accent)"),
            ("color", "var(--brand-on-accent)"),
            ("border", "1px solid var(--brand-accent)"),
        ],
        "secondary": [
            ("background", "transparent"),
            ("color", "var(--brand-accent)"),
            ("border", "1px solid var(--brand-accent)"),
        ],
        "ghost": [
            ("background", "transparent"),
            ("color", "var(--brand-text)"),
            ("border", "1px solid transparent"),
        ],
    }[variant_key]
    return colors + _geometry(facts)


BUTTON = {
    "name": "Button",
    "slug": "button",
    "tag": "button",
    "sample": "Get started",
    "live_class": "atom-btn",   # class="atom-btn atom-btn-primary" in the guide
    "snippet_class": "btn",     # clean .btn-primary in the copy-paste snippet
    "tokens": ["accent", "on-accent", "text"],  # tokens the snippet :root declares
    "variants": [
        {"key": "primary", "label": "Primary"},
        {"key": "secondary", "label": "Secondary"},
        {"key": "ghost", "label": "Ghost"},
    ],
    "style_fn": _button_style,
}

ATOMS = [BUTTON]


def has_components(kit: dict) -> bool:
    """Components render whenever brand tokens exist (a palette). Buttons fall
    back to default geometry when no component_facts were measured."""
    return bool(kit.get("visual", {}).get("palette"))


def _facts(kit: dict) -> dict:
    return kit.get("visual", {}).get("component_facts", {}) or {}


def _token_map(kit: dict) -> dict[str, str]:
    chrome = derive_chrome(kit.get("visual", {}).get("palette", []))
    accent, bg = chrome["accent"], chrome["bg"]
    on_accent = "#ffffff" if contrast_ratio(accent, "#ffffff") >= contrast_ratio(accent, bg) else bg
    return {"accent": accent, "text": chrome["text"], "on-accent": on_accent, "bg": bg}


def _rule(selector: str, decls: list[tuple[str, str]], indent: str = "") -> str:
    body = "".join(f"{indent}  {p}: {v};\n" for p, v in decls)
    return f"{indent}{selector} {{\n{body}{indent}}}"


def revealed_snippet(atom: dict, variant_key: str, decls: list[tuple[str, str]],
                     token_map: dict[str, str]) -> str:
    """Self-contained plain HTML/CSS: a scoped :root of resolved token values plus
    the variant rule referencing them, then the element. Copy-paste runnable."""
    cls = f'{atom["snippet_class"]}-{variant_key}'
    root_decls = [(f"--brand-{t}", token_map[t]) for t in atom["tokens"]]
    return (
        "<style>\n"
        f"{_rule(':root', root_decls)}\n"
        f"{_rule('.' + cls, decls)}\n"
        "</style>\n"
        f'<{atom["tag"]} class="{cls}">{atom["sample"]}</{atom["tag"]}>'
    )


def _render_atom(atom: dict, facts: dict, token_map: dict[str, str]) -> str:
    blocks = []
    for v in atom["variants"]:
        key, label = v["key"], v["label"]
        decls = atom["style_fn"](key, facts)
        snippet = revealed_snippet(atom, key, decls, token_map)
        snip_id = f'snip-{atom["slug"]}-{key}'
        live = (
            f'<{atom["tag"]} class="{atom["live_class"]} {atom["live_class"]}-{key}">'
            f'{atom["sample"]}</{atom["tag"]}>'
        )
        blocks.append(
            '      <div class="atom-variant">\n'
            f'        <span class="atom-label">{label}</span>\n'
            f"        {live}\n"
            f'        <button class="atom-reveal" type="button" data-reveal="{snip_id}">'
            "&lt;/&gt; Code</button>\n"
            f'        <button class="atom-copy" type="button" data-copy="'
            f'{_html.escape(snippet, quote=True)}" title="Copy code">Copy</button>\n'
            f'        <pre class="atom-snippet" id="{snip_id}" hidden><code>'
            f"{_html.escape(snippet)}</code></pre>\n"
            "      </div>"
        )
    return (
        f'    <div class="atom" id="atom-{atom["slug"]}">\n'
        f'      <h3>{atom["name"]}</h3>\n' + "\n".join(blocks) + "\n    </div>"
    )


def render_components(kit: dict) -> str:
    """Section body: every atom in the registry, each variant with a live element,
    a click-to-reveal snippet, and copy-to-clipboard. Generic over ATOMS."""
    facts = _facts(kit)
    token_map = _token_map(kit)
    return "\n".join(_render_atom(atom, facts, token_map) for atom in ATOMS)


def atoms_css(kit: dict) -> str:
    """Live CSS: the on-accent token plus one rule per atom variant, generated
    from the same style_fn the snippet uses (so live styling and Revealed Code
    stay identical)."""
    facts = _facts(kit)
    token_map = _token_map(kit)
    parts = [_rule(":root", [("--brand-on-accent", token_map["on-accent"])])]
    for atom in ATOMS:
        for v in atom["variants"]:
            decls = atom["style_fn"](v["key"], facts)
            parts.append(_rule(f'.{atom["live_class"]}-{v["key"]}', decls))
    return "\n".join(parts)
