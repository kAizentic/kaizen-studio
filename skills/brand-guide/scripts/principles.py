"""Design Principles (derived) + optional Voice & Positioning (005).

The guide's soft sections, held to the teardown honesty rules: pillars are only
synthesized from measured palette-role facts or evidenced tone descriptors, each
carrying a visible badge (Derived = measured fact; Inferred = evidenced tone).
Tone is never fabricated; palette-only pillars appear only when a role fact
genuinely supports them. Voice renders only behind an explicit build flag and
only when the kit carries positioning data.
"""

from __future__ import annotations

from chrome import derive_chrome, relative_luminance

# A "surface" pillar is only asserted for a canvas the brand genuinely commits to:
# near-black (dark-first) or near-white (light-first). A mid-tone grey is neither,
# and gets no fabricated pillar.
DARK = 0.06
LIGHT = 0.85
MAX_PILLARS = 5


def derive_pillars(kit: dict) -> list[dict]:
    """3–5 pillars, each traceable to a palette-role fact or an evidenced tone
    descriptor. Empty when nothing genuinely supports a pillar."""
    palette = kit.get("visual", {}).get("palette", [])
    by_role = {c.get("role"): c for c in palette if c.get("hex")}
    pillars: list[dict] = []

    # Surface pillar keys off the brand's actual canvas (the inferred/measured
    # background), NOT the frequency-ranked "primary" color — a dark primary on a
    # white site is a light-first brand.
    if palette:
        surface = derive_chrome(palette)["bg"]
        lum = relative_luminance(surface)
        if lum < DARK:
            pillars.append({"title": "Dark-first surface",
                            "evidence": f"the brand's canvas is {surface} (measured dark)",
                            "badge": "Derived"})
        elif lum > LIGHT:
            pillars.append({"title": "Light, open canvas",
                            "evidence": f"the brand's canvas is {surface} (measured light)",
                            "badge": "Derived"})
    accent = by_role.get("accent")
    if accent:
        pillars.append({"title": "Accent as the signal color",
                        "evidence": f'accent role {accent["hex"]} reserved for emphasis',
                        "badge": "Derived"})

    for t in kit.get("positioning", {}).get("tone", []):
        desc, ev = t.get("descriptor"), t.get("evidence")
        if desc and ev:  # never fabricate tone — require both descriptor and evidence
            pillars.append({"title": desc.capitalize(), "evidence": ev, "badge": "Inferred"})

    return pillars[:MAX_PILLARS]


def has_principles(kit: dict) -> bool:
    return bool(derive_pillars(kit))


BADGE_CLASS = {"Derived": "badge-free", "Inferred": "badge-commercial"}


def render_principles(kit: dict) -> str:
    blocks = []
    for p in derive_pillars(kit):
        badge_cls = BADGE_CLASS.get(p["badge"], "badge-commercial")
        blocks.append(
            '    <div class="pillar">\n'
            f'      <h3>{p["title"]} <span class="badge {badge_cls}">{p["badge"]}</span></h3>\n'
            f'      <p class="pillar-evidence">{p["evidence"]}</p>\n'
            "    </div>"
        )
    return "\n".join(blocks)


def has_positioning(kit: dict) -> bool:
    pos = kit.get("positioning", {})
    return bool(pos.get("value_prop_stated") or pos.get("target_buyer")
                or pos.get("messaging_themes") or pos.get("tone"))


def render_voice(kit: dict) -> str:
    pos = kit.get("positioning", {})
    blocks = []
    if pos.get("value_prop_stated"):
        blocks.append(f'    <p class="voice-valueprop">{pos["value_prop_stated"]}</p>')
    if pos.get("target_buyer"):
        blocks.append(f'    <p class="voice-buyer"><strong>Target buyer:</strong> {pos["target_buyer"]}</p>')
    themes = pos.get("messaging_themes") or []
    if themes:
        items = "".join(f"<li>{t}</li>" for t in themes)
        blocks.append(f'    <ul class="voice-themes">{items}</ul>')
    traits = [t["descriptor"] for t in pos.get("tone", []) if t.get("descriptor")]
    if traits:
        blocks.append(f'    <p class="voice-traits"><strong>Voice:</strong> {", ".join(traits)}</p>')
    return "\n".join(blocks)
