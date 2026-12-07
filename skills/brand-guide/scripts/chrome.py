"""Pure color math for the Guide Chrome: token derivation + WCAG contrast guardrail."""

from __future__ import annotations


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def rgb_css(hex_color: str) -> str:
    r, g, b = hex_to_rgb(hex_color)
    return f"rgb({r}, {g}, {b})"


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def relative_luminance(hex_color: str) -> float:
    def channel(c: int) -> float:
        s = c / 255
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(c) for c in hex_to_rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(c1: str, c2: str) -> float:
    l1, l2 = sorted((relative_luminance(c1), relative_luminance(c2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def mix(c1: str, c2: str, t: float) -> str:
    a, b = hex_to_rgb(c1), hex_to_rgb(c2)
    return rgb_to_hex(tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)))


WCAG_AA = 4.5


def _derive_neutral(seed: str, toward: str, against: str) -> str:
    """Push a palette seed color toward black/white until it reads against `against`."""
    color = seed
    for step in range(1, 21):
        if contrast_ratio(color, against) >= WCAG_AA:
            return color
        color = mix(seed, toward, step / 20)
    return toward


# A page surface is a near-neutral at one luminance pole. These thresholds decide
# whether a palette implies a light-first or dark-first canvas.
LIGHT_SURFACE = 0.7
DARK_SURFACE = 0.2


def _choose_surface(colors: list[dict]) -> str:
    """Infer the brand's canvas from usage-agnostic luminance. A near-white color
    means a light-first brand (render on it); a near-black means dark-first;
    otherwise the darkest gives the most contrast headroom. This is deliberately
    NOT the `primary` role — the most-frequent brand color is usually a
    foreground/logo color (e.g. Stripe's #0A2540 navy on a white site), not the
    surface. An explicit measured `background`/`surface` role overrides this."""
    lightest = max(colors, key=lambda c: relative_luminance(c["hex"]))["hex"]
    darkest = min(colors, key=lambda c: relative_luminance(c["hex"]))["hex"]
    if relative_luminance(lightest) >= LIGHT_SURFACE:
        return lightest
    if relative_luminance(darkest) <= DARK_SURFACE:
        return darkest
    return darkest


def derive_chrome(palette: list[dict]) -> dict:
    """Derive Guide Chrome tokens from kit palette entries ({hex, role}).

    The surface is inferred from how the brand's colors read (light-first vs
    dark-first), or taken from an explicit measured background/surface role —
    not from the frequency-ranked `primary` role. Brand-pure when a palette
    pairing is readable; otherwise falls back to derived neutrals (guardrail).
    """
    colors = [c for c in palette if c.get("hex")]
    if not colors:
        return {
            "bg": "#111111",
            "text": "#F5F5F5",
            "accent": "#888888",
            "surface": mix("#111111", "#F5F5F5", 0.08),
            "muted": mix("#F5F5F5", "#111111", 0.4),
            "fallback_used": True,
        }

    by_role = {c.get("role"): c["hex"] for c in colors}
    darkest = min(colors, key=lambda c: relative_luminance(c["hex"]))["hex"]
    lightest = max(colors, key=lambda c: relative_luminance(c["hex"]))["hex"]

    # explicit measured surface wins; else infer from luminance (never `primary`)
    bg = by_role.get("background") or by_role.get("surface") or _choose_surface(colors)
    text_candidates = [c["hex"] for c in colors if c["hex"].lower() != bg.lower()]
    text = max(text_candidates, key=lambda h: contrast_ratio(bg, h), default=None)

    fallback_used = False
    if text is None or contrast_ratio(bg, text) < WCAG_AA:
        fallback_used = True
        if relative_luminance(bg) >= 0.5:
            text = _derive_neutral(darkest, "#000000", bg)
        else:
            text = _derive_neutral(lightest, "#FFFFFF", bg)

    accent = by_role.get("accent") or next(
        (c["hex"] for c in colors if c["hex"].lower() not in (bg.lower(), text.lower())), text
    )
    return {
        "bg": bg,
        "text": text,
        "accent": accent,
        "surface": mix(bg, text, 0.08),
        "muted": mix(text, bg, 0.4),
        "fallback_used": fallback_used,
    }
