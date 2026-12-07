# Design System — kit → theme

Translate `brand_kit.json` into a Tailwind v4 + shadcn/ui theme. Measured values come
straight from the kit; everything you invent (neutrals, spacing, radius) is **derived**
and must be labeled as such in a comment.

## 1. Color: `visual.palette[]` → tokens

Map by `role`, not by array order. Brandfetch role tags (accent/dark/light) are
interpretations — keep the kit's role labels, but pick semantic token names:

| Kit role | Token | Typical use |
|---|---|---|
| `background` | `--color-surface` | page background — the **measured** page surface |
| primary | `--color-brand` | CTAs, links, brand accents (a foreground/brand color) |
| secondary | `--color-ink` | headings, dark sections, body text |
| neutral | `--color-surface` *(fallback)* | page background only when no `background` role exists |

> **The `primary` role is NOT the page background.** Extractors rank palette colors by
> frequency/area, so the "primary" (most-used) color is usually a **foreground** color —
> logo, headings, CTAs — sitting on a white/near-white canvas (e.g. Stripe's navy `#0A2540`
> on a `#F6F9FC` site). Mapping primary→background inverts the brand into a dark theme it
> never uses. Take the surface from the **measured** `background` role (the dominant *opaque*
> `backgroundColor` by area, emitted by `brand-teardown`); fall back to `neutral`, then to a
> derived near-white/near-black, only when it's absent. Decide light-first vs dark-first from
> the surface's luminance, never from `primary`.

Derive (do NOT claim as measured): `--color-brand-dark` (hover, ~15% darker),
`--color-brand-ink` (a darker brand for **small text on light** — the bright accent usually fails
WCAG AA contrast as 12–14px text on white; use `text-brand-ink` for eyebrows/tags/links, keep the
bright accent for fills + large text), `--color-surface-alt` (subtle section bg), `--color-muted`
(secondary text — avoid sub-opacity like `/80` for fine print), `--color-border`. Wire all through
Tailwind's `@theme` block so utilities (`bg-brand`, `text-ink`, `border-border`, …) inherit the brand.

For shadcn/ui: generate a theme from the same tokens (tweakcn conventions) so its
components inherit the palette instead of the default neutral set.

**Color sophistication (raise the floor — see `craft.md`):** don't ship the default flat gray ramp
on white. Derive neutrals with a subtle hue cast toward the brand (cool/warm tinted grays, not
`#888`). Give dark sections real depth (a near-black with brand undertone, not pure `#000`), and use
the bright accent with restraint — as punctuation, not fill everywhere. At least one section should
read as a committed branded surface.

## 2. Typography: `visual.typography[]`

- Map `usage` (heading / body / mono) to the type scale.
- **Licensed/paid faces (e.g. Sohne, Circular, GT-*) MUST be substituted** with a free
  near-match and the substitution recorded for the footer:

| Source face | Free stand-in |
|---|---|
| Sohne / Inter-like grotesques | Inter |
| Circular / geometric | Geist, Plus Jakarta Sans |
| Tiempos / serif | Source Serif 4, Newsreader |
| monospace | Geist Mono, JetBrains Mono |

Load via `next/font/google`; expose as `--font-sans` / `--font-mono`.

**Typographic craft (raise the floor — see `craft.md`):** set a deliberate modular scale (≈1.2–1.25
ratio), not ad-hoc sizes. Constrain body measure to ~60–75ch. Tighten tracking on display sizes
(`-0.02em`+), loosen on small caps/eyebrows. Use weight and size for hierarchy before color. One
display + one text face is usually enough — a third face is a smell.

## 3. Logo: `visual.logo`

Download into `public/` so the page is self-contained (don't hot-link a CDN URL with an
embedded API token). Inspect the SVG fill: a white logo (`theme/light`) needs a colored/
dark background; a dark logo needs a light one. Place accordingly.

## 4. Output

A `globals.css` with `:root` tokens + `@theme` mapping, a `layout.tsx` wiring the font,
and `public/logo.svg`. Comment every derived token so a reader can tell measured brand
values from UI-affordance guesses.
